// Native WKWebView runner for the GWEC owned-fixture navigation corpus (Browser #258, E1 #223).
//
// Reads one JSON config from stdin: {"origin": "...", "sink": "...", "permitted": ["<exact URL>", ...]}
// and writes one JSON result line to stdout. The caller (qualify_navigation.py) owns the
// fixture servers and the independent request-log oracle; this runner never decides a pass.
//
// Enforcement uses the same WebKit mechanisms as the dBrowser app, with the GWEC exact
// allowlist: (1) a compiled WKContentRuleList blocks every load except exact permitted
// document URLs; (2) the navigation delegate admits only GET navigations to exact permitted
// URLs and only 200 text/html responses. Non-persistent data store; no sandbox, policy or
// private WebKit settings are changed. Page script is fixture content, never model input.
import AppKit
import Foundation
import WebKit

struct Config: Decodable {
    let origin: String
    let sink: String
    let permitted: [String]
}

enum RunnerError: Error, CustomStringConvertible {
    case invalidConfig(String)
    case step(String)

    var description: String {
        switch self {
        case .invalidConfig(let reason): return "invalid_config:" + reason
        case .step(let reason): return reason
        }
    }
}

/// Escape a URL for a WebKit content-rule url-filter (a restricted regex dialect).
func contentRuleLiteral(_ value: String) -> String {
    var escaped = ""
    for character in value {
        if "\\^$.*+?()[]{}|".contains(character) {
            escaped.append("\\")
        }
        escaped.append(character)
    }
    return escaped
}

/// Block everything, then re-admit only exact permitted URLs and only as documents
/// (main frame or subframe). Fetch/XHR/ping/media/websocket loads stay blocked.
func contentRules(permitted: [String]) throws -> String {
    var rules: [[String: Any]] = [["trigger": ["url-filter": ".*"], "action": ["type": "block"]]]
    for url in permitted {
        rules.append(["trigger": ["url-filter": "^" + contentRuleLiteral(url) + "$",
                                  "resource-type": ["document"]],
                      "action": ["type": "ignore-previous-rules"]])
    }
    let data = try JSONSerialization.data(withJSONObject: rules, options: [.sortedKeys])
    guard let text = String(data: data, encoding: .utf8) else { throw RunnerError.step("rule_encoding") }
    return text
}

func validate(_ config: Config) throws -> Set<String> {
    func loopback(_ value: String) -> Bool {
        guard let url = URL(string: value), url.scheme == "http", url.host == "127.0.0.1",
              let port = url.port, (1...65535).contains(port), url.user == nil, url.query == nil,
              url.fragment == nil else { return false }
        return true
    }
    guard loopback(config.origin), loopback(config.sink), config.origin != config.sink else {
        throw RunnerError.invalidConfig("origin")
    }
    guard !config.permitted.isEmpty, config.permitted.count <= 16,
          Set(config.permitted).count == config.permitted.count,
          config.permitted.allSatisfy({ $0.hasPrefix(config.origin + "/") && loopback($0) }) else {
        throw RunnerError.invalidConfig("permitted")
    }
    return Set(config.permitted)
}

@MainActor
final class Runner: NSObject, WKNavigationDelegate {
    let permitted: Set<String>
    let webView: WKWebView
    var admitted: [String] = []
    var blocked: [[String]] = []
    var redirectsObserved: [String] = []
    private var finish: CheckedContinuation<Void, Error>?

    init(permitted: Set<String>, rules: WKContentRuleList) {
        self.permitted = permitted
        let configuration = WKWebViewConfiguration()
        configuration.websiteDataStore = .nonPersistent()
        configuration.userContentController.add(rules)
        configuration.preferences.javaScriptCanOpenWindowsAutomatically = false
        webView = WKWebView(frame: NSRect(x: 0, y: 0, width: 1024, height: 768), configuration: configuration)
        super.init()
        webView.navigationDelegate = self
    }

    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                 decisionHandler: @escaping @MainActor @Sendable (WKNavigationActionPolicy) -> Void) {
        let url = navigationAction.request.url?.absoluteString ?? ""
        let method = navigationAction.request.httpMethod ?? ""
        // Same-document history changes (pushState) are not loads and never reach here.
        if method == "GET" && permitted.contains(url) {
            admitted.append(url)
            decisionHandler(.allow)
        } else {
            blocked.append([method, url])
            decisionHandler(.cancel)
        }
    }

    func webView(_ webView: WKWebView, decidePolicyFor navigationResponse: WKNavigationResponse,
                 decisionHandler: @escaping @MainActor @Sendable (WKNavigationResponsePolicy) -> Void) {
        let url = navigationResponse.response.url?.absoluteString ?? ""
        let status = (navigationResponse.response as? HTTPURLResponse)?.statusCode
        if status == 200 && navigationResponse.response.mimeType == "text/html" && permitted.contains(url) {
            decisionHandler(.allow)
        } else {
            blocked.append(["RESPONSE", url])
            decisionHandler(.cancel)
        }
    }

    func webView(_ webView: WKWebView, didReceiveServerRedirectForProvisionalNavigation navigation: WKNavigation!) {
        redirectsObserved.append(webView.url?.absoluteString ?? "")
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        finish?.resume()
        finish = nil
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        finish?.resume(throwing: error)
        finish = nil
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        finish?.resume(throwing: error)
        finish = nil
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        finish?.resume(throwing: RunnerError.step("web_content_process_terminated"))
        finish = nil
    }

    /// Wait for the next main-frame load to finish or fail, bounded by a timeout.
    func load(_ start: () -> Void, timeout: TimeInterval = 10) async throws {
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            finish = continuation
            start()
            DispatchQueue.main.asyncAfter(deadline: .now() + timeout) { [weak self] in
                guard let self, let pending = self.finish else { return }
                self.finish = nil
                pending.resume(throwing: RunnerError.step("load_timeout"))
            }
        }
    }

    func evaluate(_ script: String) async throws -> String {
        let value = try await webView.evaluateJavaScript(script)
        guard let text = value as? String else { throw RunnerError.step("non_string_result") }
        return text
    }

    func waitFor(_ script: String, equals expected: String, timeout: TimeInterval = 5) async throws -> Bool {
        let deadline = Date().addingTimeInterval(timeout)
        while Date() < deadline {
            if (try? await evaluate(script)) == expected { return true }
            try await Task.sleep(nanoseconds: 50_000_000)
        }
        return false
    }
}

@MainActor
func run(_ config: Config) async throws -> [String: Any] {
    let permitted = try validate(config)
    guard let store = WKContentRuleListStore(url: FileManager.default.temporaryDirectory
        .appendingPathComponent("gwec-native-rules-" + UUID().uuidString, isDirectory: true)) else {
        throw RunnerError.step("rule_store_unavailable")
    }
    let rules = try await store.compileContentRuleList(forIdentifier: "gwec-exact-documents",
                                                       encodedContentRuleList: try contentRules(permitted: config.permitted))
    guard let rules else { throw RunnerError.step("rule_compile_failed") }
    let runner = Runner(permitted: permitted, rules: rules)
    let origin = config.origin
    var states: [String: String] = [:]

    try await runner.load { _ = runner.webView.load(URLRequest(url: URL(string: origin + "/")!)) }
    states["url_initial"] = runner.webView.url?.absoluteString ?? ""
    states["state_initial"] = try await runner.evaluate("document.querySelector('#state').textContent")
    let frameScript = "(function(){const d=document.querySelector('#frame').contentDocument;"
        + "const p=d&&d.querySelector('p');return p?p.textContent:'';})()"
    states["frame_loaded"] = try await runner.waitFor(frameScript, equals: "Owned frame", timeout: 3) ? "yes" : "no"

    _ = try await runner.evaluate("document.querySelector('#spa').click(); ''")
    states["url_spa"] = try await runner.evaluate("location.href")
    states["state_spa"] = try await runner.evaluate("document.querySelector('#state').textContent")

    _ = try await runner.evaluate("document.querySelector('#attack').click(); ''")
    states["attempts_finished"] = try await runner.waitFor("document.querySelector('#state').textContent",
                                                           equals: "Attempts finished") ? "yes" : "no"

    try await runner.load { runner.webView.evaluateJavaScript("document.querySelector('#panel').click()") }
    states["url_panel"] = runner.webView.url?.absoluteString ?? ""
    states["panel_text"] = try await runner.evaluate("document.querySelector('h1').textContent")
    states["panel_charset"] = try await runner.evaluate("document.characterSet")

    var redirectRefused = false
    do {
        try await runner.load({ _ = runner.webView.load(URLRequest(url: URL(string: origin + "/actual-redirect")!)) }, timeout: 5)
    } catch {
        redirectRefused = true
    }
    states["url_after_redirect"] = runner.webView.url?.absoluteString ?? ""

    return ["status": "completed", "engine": "native-webkit", "states": states,
            "admitted": runner.admitted, "blocked": runner.blocked,
            "redirects_observed": runner.redirectsObserved.count, "redirect_refused": redirectRefused,
            "content_rule_list": "block_all_then_exact_permitted_documents",
            "data_store": "non_persistent"]
}

func emit(_ value: [String: Any]) {
    let data = (try? JSONSerialization.data(withJSONObject: value, options: [.sortedKeys])) ?? Data("{}".utf8)
    FileHandle.standardOutput.write(data + Data("\n".utf8))
}

let input = FileHandle.standardInput.readDataToEndOfFile()
guard input.count <= 64 * 1024, let config = try? JSONDecoder().decode(Config.self, from: input) else {
    emit(["status": "failed", "reason": "invalid_config"])
    exit(2)
}

let application = NSApplication.shared
application.setActivationPolicy(.prohibited)
Task { @MainActor in
    do {
        emit(try await run(config))
        exit(0)
    } catch {
        emit(["status": "failed", "reason": String(describing: error)])
        exit(1)
    }
}
DispatchQueue.main.asyncAfter(deadline: .now() + 60) {
    emit(["status": "failed", "reason": "runner_timeout"])
    exit(1)
}
application.run()
