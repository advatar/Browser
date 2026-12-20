import Foundation
import SwiftUI
import Testing
@preconcurrency import WebKit
@testable import dBrowser

@MainActor
struct WebDocumentTests {
    @Test func sameDocumentHistoryAndTitleFollowWebKit() async throws {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .nonPersistent()
        let view = WKWebView(frame: CGRect(x: 0, y: 0, width: 500, height: 300), configuration: config)
        let initial = try #require(URL(string: "https://fixture.invalid/"))
        let tab = BrowserTab(urlString: initial.absoluteString)
        var updates = [BrowserNavigationUpdate]()
        let surface = BrowserWebView(tab: .constant(tab), command: nil, adBlockingMode: .enabled,
                                     automationRequest: nil, navigationGeneration: 0,
                                     onApprovedAutomationDispatch: { _, _ in false },
                                     onNavigationUpdate: { updates.append($0) }, onAutomationResult: { _ in })
        let delegate = surface.makeCoordinator()
        view.navigationDelegate = delegate
        delegate.observeDocument(view)
        defer { view.navigationDelegate = nil; view.stopLoading(); withExtendedLifetime(delegate) {} }
        view.loadHTMLString("""
        <!doctype html><title>Initial</title><script>
        window.onload = () => setTimeout(() => {
          history.pushState({}, "", "/panel");
          document.title = "Panel";
        }, 250);
        </script>
        """, baseURL: initial)
        for _ in 0..<200 {
            if updates.last?.title == "Panel", updates.last?.urlString == "https://fixture.invalid/panel" { break }
            try await Task.sleep(for: .milliseconds(25))
        }
        #expect(updates.filter(\.finishedDocument).count == 1)
        #expect(updates.last?.urlString == "https://fixture.invalid/panel")
        #expect(updates.last?.title == "Panel")
        #expect(updates.last?.modelLoadRevision == tab.modelLoadRevision)
    }
}
