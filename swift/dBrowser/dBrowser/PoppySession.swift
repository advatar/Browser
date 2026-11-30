import CryptoKit
import Foundation

/// The delegated key is scoped to one user/company pair. The operator's root
/// private key stays outside this request signer.
nonisolated struct PoppySignedOutSession {
    enum Failure: Error, Equatable {
        case invalidDelegation
        case invalidDestination
        case expired
    }

    let clientID: URL
    let companyID: URL
    let subject: String
    let sessionID: String
    private let key: P256.Signing.PrivateKey
    private let delegation: String
    private let expiresAt: TimeInterval
    private let issuedAt: TimeInterval
    private let endpoint: URL

    init(
        clientID: URL,
        companyID: URL,
        endpoint: URL,
        subject: String,
        delegatedKey: P256.Signing.PrivateKey,
        delegation: String,
        trustedOperatorKey: P256.Signing.PublicKey,
        trustedOperatorKeyID: String,
        now: Date = Date()
    ) throws {
        guard PoppyDiscovery.publicHTTPS(clientID), PoppyDiscovery.publicHTTPS(companyID),
              PoppyDiscovery.publicHTTPS(endpoint), endpoint.query == nil, endpoint.fragment == nil,
              !subject.isEmpty, subject.count <= 128,
              subject.allSatisfy({ $0.isASCII && ($0.isLetter || $0.isNumber || $0 == "_" || $0 == "-") }),
              let header = try? PoppyJWT.header(delegation),
              header.typ == "poppy-delegation+jwt", header.alg == "ES256",
              !trustedOperatorKeyID.isEmpty, header.kid == trustedOperatorKeyID,
              PoppyJWT.verify(delegation, key: trustedOperatorKey),
              let claims = try? PoppyJWT.payload(delegation, as: PoppyDelegationClaims.self),
              claims.iss == clientID.absoluteString,
              claims.cnf.jwk == PoppyJWK(key: delegatedKey.publicKey),
              claims.exp > now.timeIntervalSince1970, claims.iat <= now.timeIntervalSince1970,
              claims.exp > claims.iat, claims.exp - claims.iat <= 86_400,
              !claims.jti.isEmpty else { throw Failure.invalidDelegation }
        self.clientID = clientID
        self.companyID = companyID
        self.endpoint = endpoint
        self.issuedAt = claims.iat
        self.subject = subject
        self.sessionID = UUID().uuidString
        self.key = delegatedKey
        self.delegation = delegation
        self.expiresAt = claims.exp
    }

    /// The caller supplies a configured endpoint, never a model-selected URL.
    func request(to endpoint: URL, query: [URLQueryItem], now: Date = Date()) throws -> URLRequest {
        guard now.timeIntervalSince1970 >= issuedAt, now.timeIntervalSince1970 < expiresAt else { throw Failure.expired }
        guard endpoint == self.endpoint, PoppyDiscovery.publicHTTPS(endpoint), endpoint.query == nil, endpoint.fragment == nil,
              var components = URLComponents(url: endpoint, resolvingAgainstBaseURL: false) else {
            throw Failure.invalidDestination
        }
        components.queryItems = query.isEmpty ? nil : query
        guard let target = components.url else { throw Failure.invalidDestination }
        let header = PoppyJWT.Header(
            typ: "poppy-session+jwt", alg: "ES256",
            kid: PoppyJWK(key: key.publicKey).thumbprint, poppy_dlg: delegation
        )
        let claims = PoppySessionClaims(
            iss: clientID.absoluteString, aud: companyID.absoluteString,
            sid: sessionID, sub: subject, htm: "GET", htu: endpoint.absoluteString,
            iat: now.timeIntervalSince1970, jti: UUID().uuidString
        )
        var request = URLRequest(url: target)
        request.httpMethod = "GET"
        request.setValue("application/json", forHTTPHeaderField: "Accept")
        request.setValue("1.0", forHTTPHeaderField: "Poppy-Version")
        request.setValue(try PoppyJWT.sign(header: header, payload: claims, key: key), forHTTPHeaderField: "Poppy-Session")
        return request
    }
}

nonisolated struct PoppyJWK: Codable, Equatable {
    let kty: String
    let crv: String
    let x: String
    let y: String

    init(key: P256.Signing.PublicKey) {
        let bytes = key.x963Representation
        kty = "EC"
        crv = "P-256"
        x = PoppyJWT.base64url(bytes.subdata(in: 1..<33))
        y = PoppyJWT.base64url(bytes.subdata(in: 33..<65))
    }

    var thumbprint: String {
        // RFC 7638 requires precisely these members in lexicographic order.
        let canonical = "{\"crv\":\"\(crv)\",\"kty\":\"\(kty)\",\"x\":\"\(x)\",\"y\":\"\(y)\"}"
        return PoppyJWT.base64url(Data(SHA256.hash(data: Data(canonical.utf8))))
    }

    func publicKey() throws -> P256.Signing.PublicKey {
        guard kty == "EC", crv == "P-256",
              let xBytes = PoppyJWT.decode64(x), xBytes.count == 32,
              let yBytes = PoppyJWT.decode64(y), yBytes.count == 32 else {
            throw PoppySignedOutSession.Failure.invalidDelegation
        }
        return try P256.Signing.PublicKey(x963Representation: Data([4]) + xBytes + yBytes)
    }
}

nonisolated struct PoppyDelegationClaims: Codable {
    struct Confirmation: Codable { let jwk: PoppyJWK }
    let iss: String
    let cnf: Confirmation
    let iat: Double
    let exp: Double
    let jti: String
}

nonisolated struct PoppySessionClaims: Codable {
    let iss: String
    let aud: String
    let sid: String
    let sub: String
    let htm: String
    let htu: String
    let iat: Double
    let jti: String
}

nonisolated enum PoppyJWT {
    struct Header: Codable {
        let typ: String
        let alg: String
        let kid: String
        var poppy_dlg: String? = nil
    }

    static func base64url(_ data: Data) -> String {
        data.base64EncodedString().replacingOccurrences(of: "+", with: "-")
            .replacingOccurrences(of: "/", with: "_").replacingOccurrences(of: "=", with: "")
    }

    static func decode64(_ text: String) -> Data? {
        guard text.allSatisfy({ $0.isASCII && ($0.isLetter || $0.isNumber || $0 == "-" || $0 == "_") }) else {
            return nil
        }
        let padded = text.replacingOccurrences(of: "-", with: "+").replacingOccurrences(of: "_", with: "/")
        return Data(base64Encoded: padded + String(repeating: "=", count: (4 - padded.count % 4) % 4))
    }

    static func sign<T: Encodable>(header: Header, payload: T, key: P256.Signing.PrivateKey) throws -> String {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]
        let input = try base64url(encoder.encode(header)) + "." + base64url(encoder.encode(payload))
        return try input + "." + base64url(key.signature(for: Data(input.utf8)).rawRepresentation)
    }

    static func parts(_ token: String) throws -> [String] {
        guard token.utf8.count <= 16_384 else { throw PoppySignedOutSession.Failure.invalidDelegation }
        let parts = token.split(separator: ".", omittingEmptySubsequences: false).map(String.init)
        guard parts.count == 3 else { throw PoppySignedOutSession.Failure.invalidDelegation }
        return parts
    }

    static func header(_ token: String) throws -> Header {
        let pieces = try parts(token)
        guard let data = decode64(pieces[0]) else { throw PoppySignedOutSession.Failure.invalidDelegation }
        return try JSONDecoder().decode(Header.self, from: data)
    }

    static func payload<T: Decodable>(_ token: String, as type: T.Type) throws -> T {
        let pieces = try parts(token)
        guard let data = decode64(pieces[1]) else { throw PoppySignedOutSession.Failure.invalidDelegation }
        return try JSONDecoder().decode(type, from: data)
    }

    static func verify(_ token: String, key: P256.Signing.PublicKey) -> Bool {
        guard let pieces = try? parts(token), let raw = decode64(pieces[2]),
              let signature = try? P256.Signing.ECDSASignature(rawRepresentation: raw) else { return false }
        return key.isValidSignature(signature, for: Data((pieces[0] + "." + pieces[1]).utf8))
    }
}
