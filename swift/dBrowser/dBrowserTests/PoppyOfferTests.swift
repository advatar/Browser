import CryptoKit
import Foundation
import Testing
@testable import dBrowser

struct PoppyOfferTests {
    @Test func fixtureChecksBothSignaturesAndExactRequestClaims() throws {
        let provider = PoppyOfferFixture()
        let now = Date()
        let session = try provider.session(now: now)
        let query = try PoppyOfferQuery(origin: "arn", destination: "lhr")
        let request = try session.request(to: PoppyOfferFixture.endpointURL, query: query.fields, now: now)
        let claims = try provider.verify(request, now: now)
        #expect(claims.sub == session.subject)
        #expect(claims.htm == "GET")
        #expect(claims.htu == PoppyOfferFixture.endpointURL.absoluteString)
        #expect(claims.aud == PoppyOfferFixture.companyID.absoluteString)
        #expect(request.url?.query == "origin=ARN&destination=LHR")
        let token = try #require(request.value(forHTTPHeaderField: "Poppy-Session"))
        let payloadPart = try #require(PoppyJWT.parts(token).dropFirst().first)
        let payload = try #require(PoppyJWT.decode64(payloadPart))
        let object = try #require(JSONSerialization.jsonObject(with: payload) as? [String: Any])
        #expect(object["ath"] == nil)
        #expect(object["agent_id"] == nil)
        #expect(Set(object.keys) == Set(["iss", "aud", "sid", "sub", "htm", "htu", "iat", "jti"]))
        #expect(throws: PoppyOfferClient.Failure.accessRefused) {
            try provider.verify(request, now: now)
        }
    }

    @Test func subjectsStayPairwiseWhileSessionsAndRequestIDsChange() throws {
        let provider = PoppyOfferFixture()
        let first = try provider.session()
        let second = try provider.session()
        let other = try provider.session(companyID: URL(string: "https://other.example")!)
        #expect(first.subject == second.subject)
        #expect(first.subject != other.subject)
        #expect(first.sessionID != second.sessionID)
        let a = try first.request(to: PoppyOfferFixture.endpointURL, query: [])
        let b = try first.request(to: PoppyOfferFixture.endpointURL, query: [])
        let aClaims = try PoppyJWT.payload(
            #require(a.value(forHTTPHeaderField: "Poppy-Session")), as: PoppySessionClaims.self
        )
        let bClaims = try PoppyJWT.payload(
            #require(b.value(forHTTPHeaderField: "Poppy-Session")), as: PoppySessionClaims.self
        )
        #expect(aClaims.jti != bClaims.jti)
        #expect(aClaims.sid == bClaims.sid)
        #expect(throws: PoppySignedOutSession.Failure.invalidDestination) {
            try first.request(to: URL(string: "https://other.example/offers")!, query: [])
        }
    }

    @Test func fractionalIssuanceTimeDoesNotExpireAnImmediateRequest() throws {
        let provider = PoppyOfferFixture()
        for fraction in [0.000001, 0.123456, 0.987654, 0.999999] {
            let now = Date(timeIntervalSince1970: 1_790_000_000 + fraction)
            let session = try provider.session(now: now)
            let request = try session.request(to: PoppyOfferFixture.endpointURL, query: [], now: now)
            _ = try provider.verify(request, now: now)
        }
    }

    @Test func staleTamperedAndWrongAudienceRequestsRefuse() throws {
        let provider = PoppyOfferFixture()
        let now = Date()
        let session = try provider.session(now: now, lifetime: 600)
        let request = try session.request(to: PoppyOfferFixture.endpointURL, query: [], now: now)
        #expect(throws: PoppyOfferClient.Failure.accessRefused) {
            try provider.verify(request, now: now.addingTimeInterval(61))
        }
        var tampered = request
        tampered.httpMethod = "POST"
        #expect(throws: PoppyOfferClient.Failure.accessRefused) { try provider.verify(tampered, now: now) }

        let other = try provider.session(companyID: URL(string: "https://other.example")!, now: now)
        let wrongAudience = try other.request(to: PoppyOfferFixture.endpointURL, query: [], now: now)
        #expect(throws: PoppyOfferClient.Failure.accessRefused) { try provider.verify(wrongAudience, now: now) }

        let token = try #require(request.value(forHTTPHeaderField: "Poppy-Session"))
        var pieces = try PoppyJWT.parts(token)
        let signature = try #require(PoppyJWT.decode64(pieces[2]))
        pieces[2] = PoppyJWT.base64url(Data([signature[0] ^ 1]) + signature.dropFirst())
        tampered = request
        tampered.setValue(pieces.joined(separator: "."), forHTTPHeaderField: "Poppy-Session")
        #expect(throws: PoppyOfferClient.Failure.accessRefused) { try provider.verify(tampered, now: now) }

        #expect(throws: PoppySignedOutSession.Failure.expired) {
            try session.request(to: PoppyOfferFixture.endpointURL, query: [], now: now.addingTimeInterval(601))
        }
    }

    @Test func delegationMustMatchKeyIssuerSignatureAndLifetime() throws {
        let root = P256.Signing.PrivateKey()
        let key = P256.Signing.PrivateKey()
        let now = Date()
        let validHeader = PoppyJWT.Header(
            typ: "poppy-delegation+jwt", alg: "ES256", kid: "operator-key-1"
        )
        func delegation(issuer: String, lifetime: Double, signingKey: P256.Signing.PrivateKey) throws -> String {
            try PoppyJWT.sign(
                header: validHeader,
                payload: PoppyDelegationClaims(
                    iss: issuer, cnf: .init(jwk: PoppyJWK(key: key.publicKey)),
                    iat: now.timeIntervalSince1970, exp: now.timeIntervalSince1970 + lifetime, jti: UUID().uuidString
                ), key: signingKey
            )
        }
        func session(_ token: String, delegatedKey: P256.Signing.PrivateKey = key) throws -> PoppySignedOutSession {
            try PoppySignedOutSession(
                clientID: PoppyOfferFixture.clientID, companyID: PoppyOfferFixture.companyID,
                endpoint: PoppyOfferFixture.endpointURL, subject: UUID().uuidString, delegatedKey: delegatedKey,
                delegation: token, trustedOperatorKey: root.publicKey, trustedOperatorKeyID: "operator-key-1", now: now
            )
        }
        let valid = try delegation(issuer: PoppyOfferFixture.clientID.absoluteString, lifetime: 600, signingKey: root)
        _ = try session(valid)
        #expect(throws: PoppySignedOutSession.Failure.invalidDelegation) {
            try session(valid, delegatedKey: P256.Signing.PrivateKey())
        }
        #expect(throws: PoppySignedOutSession.Failure.invalidDelegation) {
            try session(delegation(issuer: "https://wrong.example/agent.json", lifetime: 600, signingKey: root))
        }
        #expect(throws: PoppySignedOutSession.Failure.invalidDelegation) {
            try session(delegation(issuer: PoppyOfferFixture.clientID.absoluteString, lifetime: 86_401, signingKey: root))
        }
        #expect(throws: PoppySignedOutSession.Failure.invalidDelegation) {
            try session(delegation(issuer: PoppyOfferFixture.clientID.absoluteString, lifetime: -1, signingKey: root))
        }
        #expect(throws: PoppySignedOutSession.Failure.invalidDelegation) {
            try session(delegation(issuer: PoppyOfferFixture.clientID.absoluteString, lifetime: 600, signingKey: P256.Signing.PrivateKey()))
        }
    }

    @Test func signedOfferRequestRunsThroughOfflineProvider() async throws {
        let query = try PoppyOfferQuery(origin: "ARN", destination: "LHR")
        let client = try PoppyOfferFixture.shared.client()
        let offers = try await client.offers(for: query, configuration: PoppyOfferFixture.configuration())
        #expect(offers.map(\.id) == ["fixture-aisle", "fixture-window"])
        let ranked = PoppyOfferRanking.rank(offers, approvedSummaries: ["User prefers window seats."])
        #expect(ranked.map(\.id) == ["fixture-window", "fixture-aisle"])
        #expect(ranked.first?.matchingPreferences == 1)
        let again = try await client.offers(for: query, configuration: PoppyOfferFixture.configuration())
        #expect(again == offers)
    }

    @Test func ambiguousUnavailableAndHistoricalPreferencesPreserveOrder() throws {
        let offers = [
            PoppyOffer(id: "a", title: "Aisle", features: ["aisle seat"]),
            PoppyOffer(id: "w", title: "Window", features: ["window seat"])
        ]
        for summaries in [[], ["I avoid window seats."], ["I used to prefer window seats."], ["window seats"],
                          ["I prefer window seats but avoid them on night flights."]] {
            #expect(PoppyOfferRanking.rank(offers, approvedSummaries: summaries).map(\.id) == ["a", "w"])
        }
        #expect(PoppyOfferRanking.rank(offers, approvedSummaries: ["I prefer window seats.", "I prefer window seats."])
            .first?.matchingPreferences == 1)
        #expect(throws: PoppyOfferClient.Failure.invalidQuery) {
            try PoppyOfferQuery(origin: "ARN&secret=x", destination: "LHR")
        }
    }

    @Test func rejectsOversizedMismatchedDuplicateAndRedirectResponses() async throws {
        let client = try PoppyOfferFixture.shared.client()
        for origin in ["BIG", "RTE", "DUP", "RED"] {
            let query = try PoppyOfferQuery(origin: origin, destination: "LHR")
            let configuration = URLSessionConfiguration.ephemeral
            configuration.protocolClasses = [PoppyInvalidOfferFixtureProtocol.self]
            do {
                _ = try await client.offers(for: query, configuration: configuration)
                Issue.record("Accepted invalid fixture response for \(origin)")
            } catch {
                #expect(error is PoppyOfferClient.Failure)
            }
        }
    }

    @Test func offerContractMustBeAdvertisedAndExplicitlyReadOnly() throws {
        let manifest = try PoppyDiscovery.manifest(
            from: PoppyOfferFixture.manifestData,
            servedAt: URL(string: "https://travel.example/.well-known/poppy.json")!
        )
        #expect(throws: PoppyOfferClient.Failure.invalidEndpoint) {
            try PoppyOfferEndpoint(
                manifest: manifest, descriptionURL: URL(string: "https://other.example/openapi.json")!,
                description: PoppyOfferFixture.descriptionData
            )
        }
        let text = try #require(String(data: PoppyOfferFixture.descriptionData, encoding: .utf8))
        for invalid in [
            text.replacingOccurrences(of: "\"security\":[]", with: "\"security\":[{\"oauth\":[\"write\"]}]"),
            text.replacingOccurrences(of: "\"get\"", with: "\"post\""),
            text.replacingOccurrences(of: "https://travel.example", with: "http://travel.example")
        ] {
            #expect(throws: PoppyOfferClient.Failure.invalidEndpoint) {
                try PoppyOfferEndpoint(
                    manifest: manifest, descriptionURL: PoppyOfferFixture.descriptionURL, description: Data(invalid.utf8)
                )
            }
        }
    }
}

private final class PoppyInvalidOfferFixtureProtocol: URLProtocol, @unchecked Sendable {
    override class func canInit(with request: URLRequest) -> Bool { true }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }

    override func startLoading() {
        guard let url = request.url,
              let origin = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems?
                .first(where: { $0.name == "origin" })?.value else {
            client?.urlProtocol(self, didFailWithError: URLError(.badURL))
            return
        }
        let data: Data
        switch origin {
        case "BIG": data = Data(repeating: 32, count: 65_537)
        case "DUP": data = Data("""
            {"origin":"DUP","destination":"LHR","offers":[
            {"id":"same","title":"First","features":[]},{"id":"same","title":"Second","features":[]}]}
            """.utf8)
        default: data = Data("""
            {"origin":"WRONG","destination":"LHR","offers":[]}
            """.utf8)
        }
        guard let response = HTTPURLResponse(
            url: url, statusCode: origin == "RED" ? 302 : 200, httpVersion: "HTTP/1.1",
            headerFields: ["Location": "https://other.example/offers"]
        ) else { return }
        client?.urlProtocol(self, didReceive: response, cacheStoragePolicy: .notAllowed)
        client?.urlProtocol(self, didLoad: data)
        client?.urlProtocolDidFinishLoading(self)
    }

    override func stopLoading() {}
}
