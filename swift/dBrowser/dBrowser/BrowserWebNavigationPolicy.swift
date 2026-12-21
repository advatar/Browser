import Foundation

/// Admission for web content, not authority to invoke an operating-system URL
/// handler. Keep this Foundation-only so the exact production policy can also
/// be compiled by the portable regression runner.
enum BrowserWebNavigationPolicy {
    nonisolated static func admittedURL(from rawValue: String) -> URL? {
        guard rawValue == rawValue.trimmingCharacters(in: .whitespacesAndNewlines),
              !rawValue.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains),
              !rawValue.contains("\\"),
              var components = URLComponents(string: rawValue),
              let scheme = components.scheme?.lowercased(),
              scheme == "http" || scheme == "https",
              let host = components.host,
              !host.isEmpty,
              !host.unicodeScalars.contains(where: CharacterSet.whitespacesAndNewlines.contains),
              !host.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains),
              !host.contains("\\"),
              components.user == nil,
              components.password == nil else {
            return nil
        }
        if let port = components.port, !(1...65_535).contains(port) {
            return nil
        }
        components.scheme = scheme
        return components.url
    }

    nonisolated static func allowsNavigation(
        to url: URL?,
        opensNewWindow: Bool = false,
        requestsDownload: Bool = false
    ) -> Bool {
        guard !opensNewWindow, !requestsDownload, let url else { return false }
        return admittedURL(from: url.absoluteString) != nil
    }

    nonisolated static func allowsResponse(
        url: URL?,
        canShowMIMEType: Bool,
        contentDisposition: String? = nil
    ) -> Bool {
        guard canShowMIMEType, allowsNavigation(to: url) else { return false }
        guard let contentDisposition else { return true }
        guard !contentDisposition.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains) else {
            return false
        }
        let disposition = contentDisposition.split(separator: ";", maxSplits: 1, omittingEmptySubsequences: false)[0]
            .trimmingCharacters(in: .whitespacesAndNewlines)
            .lowercased()
        return disposition == "inline"
    }

    /// There is deliberately no system-opening fallback. The caller supplies
    /// only its existing in-app navigation operation.
    @discardableResult
    nonisolated static func openWebLink(_ rawValue: String, navigate: (URL) -> Void) -> Bool {
        guard let url = admittedURL(from: rawValue) else { return false }
        navigate(url)
        return true
    }
}
