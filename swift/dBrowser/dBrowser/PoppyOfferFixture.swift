import CryptoKit
import Foundation

/// Offline qualification provider. Its root key, identities and replay set exist
/// only in memory and are never published as a production agent identity.
nonisolated final class PoppyOfferFixture: @unchecked Sendable {
    static let shared = PoppyOfferFixture()
    static let clientID = URL(string: "https://agent.example/agent.json")!
    static let companyID = URL(string: "https://travel.example")!
    static let endpointURL = URL(string: "https://travel.example/offers")!
    static let descriptionURL = URL(string: "https://travel.example/openapi.json")!
    static let manifestData = Data("""
    {"protocol_version":"1.0","organization":{"name":"Local travel fixture","domain":"travel.example"},
     "apis":[{"type":"openapi","url":"https://travel.example/openapi.json"}]}
    """.utf8)
    static let descriptionData = Data("""
    {"openapi":"3.1.0","servers":[{"url":"https://travel.example"}],"paths":{"/offers":{"get":{
      "operationId":"previewOffers","security":[],
      "parameters":[
        {"name":"origin","in":"query","required":true,"schema":{"type":"string"}},
        {"name":"destination","in":"query","required":true,"schema":{"type":"string"}}],
      "responses":{"200":{"description":"Synthetic offers"}}}}}}
    """.utf8)

    private let operatorKey = P256.Signing.PrivateKey()
    private let lock = NSLock()
    private var subjects: [URL: String] = [:]
    private var seenRequests: Set<String> = []

    func session(
        companyID: URL = PoppyOfferFixture.companyID,
        now: Date = Date(),
        lifetime: TimeInterval = 600
    ) throws -> PoppySignedOutSession {
        let subject = lock.withLock {
            if let subject = subjects[companyID] { return subject }
            let subject = UUID().uuidString
            subjects[companyID] = subject
            return subject
        }
        let key = P256.Signing.PrivateKey()
        let delegation = try PoppyJWT.sign(
            header: .init(typ: "poppy-delegation+jwt", alg: "ES256", kid: PoppyJWK(key: operatorKey.publicKey).thumbprint),
            payload: PoppyDelegationClaims(
                iss: Self.clientID.absoluteString, cnf: .init(jwk: PoppyJWK(key: key.publicKey)),
                iat: now.timeIntervalSince1970, exp: now.timeIntervalSince1970 + lifetime,
                jti: UUID().uuidString
            ),
            key: operatorKey
        )
        return try PoppySignedOutSession(
            clientID: Self.clientID, companyID: companyID, endpoint: Self.endpointURL,
            subject: subject, delegatedKey: key, delegation: delegation,
            trustedOperatorKey: operatorKey.publicKey,
            trustedOperatorKeyID: PoppyJWK(key: operatorKey.publicKey).thumbprint, now: now
        )
    }

    func client() throws -> PoppyOfferClient {
        let manifest = try PoppyDiscovery.manifest(
            from: Self.manifestData,
            servedAt: URL(string: "https://travel.example/.well-known/poppy.json")!
        )
        let endpoint = try PoppyOfferEndpoint(
            manifest: manifest, descriptionURL: Self.descriptionURL, description: Self.descriptionData
        )
        return PoppyOfferClient(endpoint: endpoint, identity: try session())
    }

    static func configuration() -> URLSessionConfiguration {
        let configuration = URLSessionConfiguration.ephemeral
        configuration.protocolClasses = [PoppyOfferFixtureProtocol.self]
        return configuration
    }

    /// Provider-side checks are independent of the request signer's validation.
    func verify(_ request: URLRequest, now: Date = Date()) throws -> PoppySessionClaims {
        guard let url = request.url, let components = URLComponents(url: url, resolvingAgainstBaseURL: false),
              components.scheme == "https", components.host == "travel.example",
              components.path == "/offers", components.port == nil,
              components.user == nil, components.password == nil, components.fragment == nil,
              request.httpMethod == "GET", request.httpBody == nil,
              request.value(forHTTPHeaderField: "Poppy-Version") == "1.0",
              request.value(forHTTPHeaderField: "Authorization") == nil,
              request.value(forHTTPHeaderField: "Cookie") == nil,
              request.value(forHTTPHeaderField: "Referer") == nil,
              let token = request.value(forHTTPHeaderField: "Poppy-Session"),
              let header = try? PoppyJWT.header(token),
              header.typ == "poppy-session+jwt", header.alg == "ES256",
              let delegation = header.poppy_dlg,
              let delegationHeader = try? PoppyJWT.header(delegation),
              delegationHeader.typ == "poppy-delegation+jwt", delegationHeader.alg == "ES256",
              delegationHeader.kid == PoppyJWK(key: operatorKey.publicKey).thumbprint,
              PoppyJWT.verify(delegation, key: operatorKey.publicKey),
              let delegated = try? PoppyJWT.payload(delegation, as: PoppyDelegationClaims.self),
              delegated.iss == Self.clientID.absoluteString,
              delegated.iat <= now.timeIntervalSince1970, delegated.exp > now.timeIntervalSince1970,
              delegated.exp > delegated.iat, delegated.exp - delegated.iat <= 86_400,
              !delegated.jti.isEmpty,
              header.kid == delegated.cnf.jwk.thumbprint,
              let key = try? delegated.cnf.jwk.publicKey(), PoppyJWT.verify(token, key: key),
              let claims = try? PoppyJWT.payload(token, as: PoppySessionClaims.self),
              claims.iss == Self.clientID.absoluteString, claims.aud == Self.companyID.absoluteString,
              claims.htm == "GET", claims.htu == Self.endpointURL.absoluteString,
              !claims.sid.isEmpty, !claims.sub.isEmpty, !claims.jti.isEmpty,
              claims.iat >= delegated.iat, claims.iat < delegated.exp,
              claims.iat <= now.timeIntervalSince1970 + 5,
              now.timeIntervalSince1970 - claims.iat <= 60 else {
            throw PoppyOfferClient.Failure.accessRefused
        }
        let accepted = lock.withLock {
            guard subjects[Self.companyID] == claims.sub, !seenRequests.contains(claims.jti) else { return false }
            seenRequests.insert(claims.jti)
            return true
        }
        guard accepted else { throw PoppyOfferClient.Failure.accessRefused }
        return claims
    }

    func response(to request: URLRequest) throws -> Data {
        _ = try verify(request)
        guard let url = request.url,
              let items = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems,
              items.count == 2, Set(items.map(\.name)) == Set(["origin", "destination"]),
              let origin = items.first(where: { $0.name == "origin" })?.value,
              let destination = items.first(where: { $0.name == "destination" })?.value else {
            throw PoppyOfferClient.Failure.invalidQuery
        }
        let query = try PoppyOfferQuery(origin: origin, destination: destination)
        struct Response: Encodable {
            let origin: String
            let destination: String
            let offers: [PoppyOffer]
        }
        return try JSONEncoder().encode(Response(
            origin: query.origin, destination: query.destination,
            offers: [
                .init(id: "fixture-aisle", title: "Synthetic aisle option", features: ["aisle seat"]),
                .init(id: "fixture-window", title: "Synthetic window option", features: ["window seat"])
            ]
        ))
    }
}

private nonisolated final class PoppyOfferFixtureProtocol: URLProtocol, @unchecked Sendable {
    override class func canInit(with request: URLRequest) -> Bool {
        // Intercept every request in this session, including unexpected URLs, so
        // the preview can never fall through to an actual network request.
        true
    }

    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }

    override func startLoading() {
        do {
            let data = try PoppyOfferFixture.shared.response(to: request)
            guard let url = request.url, let response = HTTPURLResponse(
                url: url, statusCode: 200, httpVersion: "HTTP/1.1",
                headerFields: ["Content-Type": "application/json"]
            ) else { throw PoppyOfferClient.Failure.invalidResponse }
            client?.urlProtocol(self, didReceive: response, cacheStoragePolicy: .notAllowed)
            client?.urlProtocol(self, didLoad: data)
            client?.urlProtocolDidFinishLoading(self)
        } catch {
            client?.urlProtocol(self, didFailWithError: error)
        }
    }

    override func stopLoading() {}
}
