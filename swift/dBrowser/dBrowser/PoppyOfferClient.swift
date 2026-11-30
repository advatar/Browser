import Foundation

nonisolated struct PoppyOfferQuery: Equatable {
    let origin: String
    let destination: String

    init(origin: String, destination: String) throws {
        func airport(_ value: String) -> String? {
            let code = value.trimmingCharacters(in: .whitespacesAndNewlines).uppercased()
            return code.utf8.count == 3 && code.utf8.allSatisfy({ (65...90).contains($0) }) ? code : nil
        }
        guard let origin = airport(origin), let destination = airport(destination), origin != destination else {
            throw PoppyOfferClient.Failure.invalidQuery
        }
        self.origin = origin
        self.destination = destination
    }

    var fields: [URLQueryItem] {
        [URLQueryItem(name: "origin", value: origin), URLQueryItem(name: "destination", value: destination)]
    }
}

nonisolated struct PoppyOffer: Codable, Equatable, Identifiable {
    let id: String
    let title: String
    let features: [String]
}

/// Explicitly configured offer schema, qualified against its advertised OpenAPI
/// operation. Arbitrary advertised GET operations are not assumed to be offer search.
nonisolated struct PoppyOfferEndpoint {
    let url: URL

    init(manifest: PoppyManifest, descriptionURL: URL, description: Data) throws {
        guard manifest.apis?.contains(where: { $0.type == "openapi" && $0.url == descriptionURL }) == true,
              description.count <= 128 * 1024,
              let api = try? JSONDecoder().decode(Description.self, from: description),
              api.openapi.hasPrefix("3.0.") || api.openapi.hasPrefix("3.1."),
              api.servers.count == 1,
              PoppyDiscovery.publicHTTPS(api.servers[0].url),
              let server = URLComponents(url: api.servers[0].url, resolvingAgainstBaseURL: false),
              server.path.isEmpty, server.query == nil, server.fragment == nil,
              let operation = api.paths["/offers"]?.get,
              operation.operationId == "previewOffers",
              api.security?.isEmpty ?? true, operation.security?.isEmpty == true,
              operation.parameters.count == 2,
              Set(operation.parameters.map(\.name)) == Set(["origin", "destination"]),
              operation.parameters.allSatisfy({ $0.location == "query" && $0.required && $0.schema.type == "string" }),
              operation.servers == nil,
              api.paths["/offers"]?.servers == nil else { throw PoppyOfferClient.Failure.invalidEndpoint }
        url = api.servers[0].url.appendingPathComponent("offers")
    }

    private struct Description: Decodable {
        struct Server: Decodable { let url: URL }
        struct Path: Decodable {
            struct Operation: Decodable {
                struct Parameter: Decodable {
                    struct Schema: Decodable { let type: String }
                    let name: String
                    let location: String
                    let required: Bool
                    let schema: Schema
                    enum CodingKeys: String, CodingKey {
                        case name, required, schema
                        case location = "in"
                    }
                }
                let operationId: String
                let security: [[String: [String]]]?
                let parameters: [Parameter]
                let servers: [Server]?
            }
            let get: Operation?
            let servers: [Server]?
        }
        let openapi: String
        let servers: [Server]
        let paths: [String: Path]
        let security: [[String: [String]]]?
    }
}

nonisolated struct PoppyOfferClient {
    enum Failure: LocalizedError, Equatable {
        case invalidQuery
        case invalidEndpoint
        case accessRefused
        case invalidResponse

        var errorDescription: String? {
            switch self {
            case .invalidQuery: "Enter two different three-letter airport codes."
            case .invalidEndpoint: "This offer endpoint does not match the configured read-only contract."
            case .accessRefused: "The offer provider refused the request."
            case .invalidResponse: "The offer provider returned an invalid response."
            }
        }
    }

    private struct Response: Codable {
        let origin: String
        let destination: String
        let offers: [PoppyOffer]
    }

    let endpoint: PoppyOfferEndpoint
    let identity: PoppySignedOutSession

    func offers(
        for query: PoppyOfferQuery, configuration: URLSessionConfiguration = .ephemeral
    ) async throws -> [PoppyOffer] {
        configuration.httpCookieStorage = nil
        configuration.httpShouldSetCookies = false
        configuration.urlCredentialStorage = nil
        configuration.urlCache = nil
        configuration.httpAdditionalHeaders = nil
        configuration.timeoutIntervalForRequest = 10
        configuration.timeoutIntervalForResource = 15
        let session = URLSession(configuration: configuration, delegate: PoppyOfferRedirects(), delegateQueue: nil)
        defer { session.invalidateAndCancel() }
        let request = try identity.request(to: endpoint.url, query: query.fields)
        let (bytes, response) = try await session.bytes(for: request)
        guard let http = response as? HTTPURLResponse,
              http.url == request.url, http.statusCode == 200 else { throw Failure.accessRefused }
        var data = Data()
        for try await byte in bytes {
            guard data.count < 65_536 else { throw Failure.invalidResponse }
            data.append(byte)
        }
        let value = try JSONDecoder().decode(Response.self, from: data)
        guard value.origin == query.origin, value.destination == query.destination,
              value.offers.count <= 20,
              Set(value.offers.map(\.id)).count == value.offers.count,
              value.offers.allSatisfy({ offer in
                  !offer.id.isEmpty && offer.id.count <= 128
                      && !offer.title.isEmpty && offer.title.count <= 200
                      && offer.features.count <= 10
                      && offer.features.allSatisfy({ !$0.isEmpty && $0.count <= 80 })
              }) else { throw Failure.invalidResponse }
        return value.offers
    }
}

/// Preference matches are a display aid. They never remove an offer or authorize
/// an action, and provider order remains the tie breaker.
nonisolated enum PoppyOfferRanking {
    struct Match: Equatable, Identifiable {
        let offer: PoppyOffer
        let matchingPreferences: Int
        var id: String { offer.id }
    }

    static func rank(_ offers: [PoppyOffer], approvedSummaries: [String]) -> [Match] {
        let preferences: Set<String> = Set(approvedSummaries.compactMap { seatingPreference($0) })
        let scored: [(index: Int, match: Match)] = offers.enumerated().map { index, offer in
            let features: Set<String> = Set(offer.features.map { $0.lowercased() })
            let count = preferences.intersection(features).count
            return (index, Match(offer: offer, matchingPreferences: count))
        }
        return scored.sorted {
            if $0.match.matchingPreferences == $1.match.matchingPreferences {
                return $0.index < $1.index
            }
            return $0.match.matchingPreferences > $1.match.matchingPreferences
        }.map { $0.match }
    }

    /// Only explicit current preferences in these bounded forms are interpreted.
    /// Negated, historical, compound and ambiguous summaries preserve provider order.
    private static func seatingPreference(_ summary: String) -> String? {
        let text = summary.lowercased().trimmingCharacters(in: .whitespacesAndNewlines)
            .trimmingCharacters(in: CharacterSet(charactersIn: "."))
        for seat in ["aisle", "window"] {
            let phrases = [
                "i prefer \(seat) seats", "i prefer a \(seat) seat", "i prefer an \(seat) seat",
                "user prefers \(seat) seats", "user prefers a \(seat) seat", "user prefers an \(seat) seat",
                "prefers \(seat) seats", "prefers a \(seat) seat", "prefers an \(seat) seat"
            ]
            if phrases.contains(text) { return "\(seat) seat" }
        }
        return nil
    }
}

nonisolated struct PoppyOfferPreview {
    let query: PoppyOfferQuery
    let offers: [PoppyOfferRanking.Match]
    let memoryNotice: String
}

private nonisolated final class PoppyOfferRedirects: NSObject, URLSessionTaskDelegate {
    func urlSession(
        _ session: URLSession,
        task: URLSessionTask,
        willPerformHTTPRedirection response: HTTPURLResponse,
        newRequest request: URLRequest,
        completionHandler: @escaping @Sendable (URLRequest?) -> Void
    ) {
        completionHandler(nil)
    }
}
