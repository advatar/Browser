import CryptoKit
import Foundation
import Security

/// The database contains display metadata only. Never derive authority from it.
struct DeveloperKeyStore: Sendable {
    let read: @Sendable () throws -> Data?
    let write: @Sendable (Data, Bool) throws -> Void

    func loadOrCreate(rotate: Bool) throws -> DeveloperAPISecrets {
        let current = try read()
        if let current, !rotate {
            guard let key = String(data: current, encoding: .utf8),
                  key.hasPrefix("sk-swiftlm-"), key.utf8.count == 43,
                  key.dropFirst(11).allSatisfy({ $0.isHexDigit && $0.isASCII }) else {
                throw CocoaError(.coderReadCorrupt)
            }
            return .recovered(key)
        }
        let secrets = DeveloperAPISecrets.generate()
        guard let key = secrets.plaintextKey else { throw CocoaError(.coderInvalidValue) }
        try write(Data(key.utf8), current != nil)
        return secrets
    }

    static func device(root: URL) -> Self {
        let account = Data(SHA256.hash(data: Data(root.standardizedFileURL.path.utf8))).base64EncodedString()
        @Sendable func identity() -> [String: Any] {
            [
                kSecClass as String: kSecClassGenericPassword,
                kSecAttrService as String: "com.advatarsystems.SwiftLM.external",
                kSecAttrAccount as String: account
            ]
        }
        return Self(read: {
            var query = identity()
            query[kSecReturnData as String] = true
            query[kSecMatchLimit as String] = kSecMatchLimitOne
            var result: CFTypeRef?
            let status = SecItemCopyMatching(query as CFDictionary, &result)
            if status == errSecItemNotFound { return nil }
            guard status == errSecSuccess, let data = result as? Data else {
                throw CocoaError(.fileReadNoPermission)
            }
            return data
        }, write: { bytes, replacing in
            let attributes: [String: Any] = [
                kSecValueData as String: bytes,
                kSecAttrAccessible as String: kSecAttrAccessibleWhenUnlockedThisDeviceOnly
            ]
            let status = replacing
                ? SecItemUpdate(identity() as CFDictionary, attributes as CFDictionary)
                : SecItemAdd(identity().merging(attributes) { _, new in new } as CFDictionary, nil)
            guard status == errSecSuccess else { throw CocoaError(.fileWriteNoPermission) }
        })
    }
}
