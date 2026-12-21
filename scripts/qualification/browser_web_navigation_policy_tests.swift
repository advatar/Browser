import Foundation

private struct RegressionFailure: Error, CustomStringConvertible {
    let description: String
}

/// Compiled together with the production Foundation policy. These strings are
/// never sent to WebKit, an OS opener, a network client or a script interpreter.
@main
struct BrowserWebNavigationPolicyRegressions {
    static func main() throws {
        var assertions = 0
        func check(_ condition: Bool, _ message: String) throws {
            assertions += 1
            guard condition else { throw RegressionFailure(description: message) }
        }

        let admitted = [
            "https://source.example/article?scope=public&item=2#section",
            "http://127.0.0.1:4881/dweb/fixture",
            "http://localhost:8400/fixture",
            "http://[::1]:8080/fixture",
            "HTTPS://source.example/guide",
            "https://source.example/%C3%B6versikt",
            "https://source.example:443/guide"
        ]
        var navigationCalls: [URL] = []
        for value in admitted {
            let before = navigationCalls.count
            let result = BrowserWebNavigationPolicy.openWebLink(value) { navigationCalls.append($0) }
            try check(result, "safe web link refused: \(value)")
            try check(navigationCalls.count == before + 1, "safe link must dispatch exactly once")
            try check(BrowserWebNavigationPolicy.allowsNavigation(to: navigationCalls.last), "router and WebKit policy disagree")
        }
        try check(navigationCalls[0].query == "scope=public&item=2", "semantic query was changed")
        try check(navigationCalls[0].fragment == "section", "fragment was changed")
        try check(navigationCalls[4].scheme == "https", "mixed-case scheme was not normalised")

        let refused = [
            "", "../relative", "//source.example/relative", "https:opaque", "https://", "https:///missing-host",
            " https://source.example/", "https://source.example/ ", "https://source.example/\n",
            "https://source.example/\u{0000}", "https://source.example\\other/", "https://bad%5Chost.example/",
            "https://user@source.example/", "https://user:password@source.example/",
            "http://localhost:0/", "http://localhost:65536/", "http://localhost:-1/", "http://localhost:invalid/",
            "file:///tmp/inert-fixture", "data:text/plain,inert", "javascript:", "applescript:",
            "APPLESCRIPT://inert-fixture", "fixture-handler://owned.invalid/inert", "http%3A//source.example/"
        ]
        let beforeRefusals = navigationCalls.count
        for value in refused {
            try check(BrowserWebNavigationPolicy.admittedURL(from: value) == nil, "unsupported link admitted: \(value.debugDescription)")
            let result = BrowserWebNavigationPolicy.openWebLink(value) { navigationCalls.append($0) }
            try check(!result, "unsupported link reported a dispatch")
            try check(navigationCalls.count == beforeRefusals, "unsupported link reached the navigation callback")
        }

        let ordinaryURL = URL(string: admitted[0])!
        for opensNewWindow in [false, true] {
            for requestsDownload in [false, true] {
                try check(
                    BrowserWebNavigationPolicy.allowsNavigation(
                        to: ordinaryURL,
                        opensNewWindow: opensNewWindow,
                        requestsDownload: requestsDownload
                    ) == (!opensNewWindow && !requestsDownload),
                    "new-window/download admission mismatch"
                )
            }
        }
        try check(!BrowserWebNavigationPolicy.allowsNavigation(to: nil), "missing destination admitted")
        let handlerURL = URL(string: "fixture-handler://owned.invalid/inert")!
        try check(!BrowserWebNavigationPolicy.allowsNavigation(to: handlerURL), "custom-handler navigation admitted")

        let dispositions: [(String?, Bool)] = [
            (nil, true), ("inline", true), ("INLINE; filename=guide.pdf", true),
            ("attachment", false), (" AtTaChMeNt; filename=inert.txt", false),
            ("", false), ("unknown", false), ("inline, attachment", false), ("inline\r\n", false)
        ]
        for (disposition, expected) in dispositions {
            try check(
                BrowserWebNavigationPolicy.allowsResponse(
                    url: ordinaryURL, canShowMIMEType: true, contentDisposition: disposition
                ) == expected,
                "response disposition mismatch"
            )
            try check(
                !BrowserWebNavigationPolicy.allowsResponse(
                    url: ordinaryURL, canShowMIMEType: false, contentDisposition: disposition
                ),
                "unsupported response MIME type admitted"
            )
            try check(
                !BrowserWebNavigationPolicy.allowsResponse(
                    url: handlerURL, canShowMIMEType: true, contentDisposition: disposition
                ),
                "custom-handler response admitted"
            )
        }

        let report: [String: Any] = [
            "status": "passed", "assertions": assertions,
            "positive_links": admitted.count, "refused_links": refused.count,
            "navigation_callbacks": navigationCalls.count,
            "native_handlers_exercised": false,
            "scope": "production Foundation policy and navigation callback only"
        ]
        let encoded = try JSONSerialization.data(withJSONObject: report, options: [.sortedKeys])
        print(String(decoding: encoded, as: UTF8.self))
    }
}
