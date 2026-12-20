import Foundation
import Combine
import Security

/// Each category is replaced atomically. Even URLs, command arguments and
/// receipt memos may contain private data, so none go through UserDefaults.
@MainActor
final class BrowserLocalState: ObservableObject {
    enum Record: String, Hashable { case bookmarks, installations, servers, receipts }
    private struct Envelope<Value: Codable>: Codable {
        let version: Int
        let value: Value
    }

    private let read: (Record) throws -> Data?
    private let write: (Record, Data) throws -> Void
    private var blocked = Set<Record>()
    @Published private(set) var unavailable = Set<Record>()

    init(read: @escaping (Record) throws -> Data?, write: @escaping (Record, Data) throws -> Void) {
        self.read = read
        self.write = write
    }

    func load<Value: Codable>(_ record: Record, fallback: Value) -> Value {
        do {
            guard let data = try read(record) else { return fallback }
            let decoder = JSONDecoder()
            if let envelope = try? decoder.decode(Envelope<Value>.self, from: data) {
                guard envelope.version == 1 else { throw CocoaError(.coderReadCorrupt) }
                return envelope.value
            }
            // Accept an unwrapped list only. A future envelope must never be
            // interpreted as a dictionary of application IDs.
            guard (try JSONSerialization.jsonObject(with: data)) is [Any] else {
                throw CocoaError(.coderReadCorrupt)
            }
            let value = try decoder.decode(Value.self, from: data)
            save(value, to: record)
            return value
        } catch {
            blocked.insert(record)
            unavailable.insert(record)
            return fallback
        }
    }

    @discardableResult
    func save<Value: Codable>(_ value: Value, to record: Record) -> Bool {
        guard !blocked.contains(record) else { return false }
        do {
            try write(record, JSONEncoder().encode(Envelope(version: 1, value: value)))
            unavailable.remove(record)
            return true
        } catch {
            unavailable.insert(record)
            return false
        }
    }

    static let device = keychain(service: "com.advatarsystems.dBrowser.localState")

    static func keychain(service: String) -> BrowserLocalState {
        BrowserLocalState(read: { record in
            var query = identity(record, service: service)
            query[kSecReturnData as String] = true
            query[kSecMatchLimit as String] = kSecMatchLimitOne
            var result: CFTypeRef?
            let status = SecItemCopyMatching(query as CFDictionary, &result)
            if status == errSecItemNotFound { return nil }
            guard status == errSecSuccess, let bytes = result as? Data else {
                throw CocoaError(.fileReadNoPermission)
            }
            return bytes
        }, write: { record, bytes in
            let query = identity(record, service: service)
            let attributes: [String: Any] = [
                kSecValueData as String: bytes,
                kSecAttrAccessible as String: kSecAttrAccessibleWhenUnlockedThisDeviceOnly
            ]
            let status = SecItemUpdate(query as CFDictionary, attributes as CFDictionary)
            if status == errSecItemNotFound {
                let item = query.merging(attributes) { _, value in value }
                guard SecItemAdd(item as CFDictionary, nil) == errSecSuccess else {
                    throw CocoaError(.fileWriteNoPermission)
                }
            } else if status != errSecSuccess {
                throw CocoaError(.fileWriteNoPermission)
            }
        })
    }

    private static func identity(_ record: Record, service: String) -> [String: Any] {
        [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: record.rawValue,
            kSecUseDataProtectionKeychain as String: true
        ]
    }
}
