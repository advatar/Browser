import Foundation
import SwiftUI
import Testing
@preconcurrency import WebKit
@testable import dBrowser

/// Observe the real coordinator's load boundary without loading any URL or
/// invoking an operating-system handler, including when a regression occurs.
@MainActor
private final class RecordingNavigationWebView: WKWebView {
    var attemptedRequests: [URLRequest] = []

    override func load(_ request: URLRequest) -> WKNavigation? {
        attemptedRequests.append(request)
        return nil
    }
}

@Suite("Browser web navigation integration")
@MainActor
struct BrowserWebNavigationPolicyIntegrationTests {
    @Test func finalWebKitLoadBoundaryRefusesUnsupportedModelDestinations() {
        for destination in ["fixture-handler://owned.invalid/inert", "file:///tmp/inert-fixture", "https:opaque"] {
            let coordinator = makeCoordinator(tab: BrowserTab(urlString: destination))
            let webView = RecordingNavigationWebView(frame: .zero, configuration: WKWebViewConfiguration())
            coordinator.processPendingWork(webView: webView)
            #expect(webView.attemptedRequests.isEmpty)
        }
    }

    @Test func supportedLocalAdapterUsesOneOriginalModelLoad() {
        let destination = "http://127.0.0.1:4881/dweb/fixture?revision=2#section"
        let coordinator = makeCoordinator(tab: BrowserTab(
            urlString: "ipfs://owned-fixture",
            loadURLString: destination,
            modelLoadRevision: 7
        ))
        let webView = RecordingNavigationWebView(frame: .zero, configuration: WKWebViewConfiguration())
        coordinator.processPendingWork(webView: webView)
        coordinator.processPendingWork(webView: webView)
        #expect(webView.attemptedRequests.count == 1)
        #expect(webView.attemptedRequests.first?.url?.absoluteString == destination)
    }

    private func makeCoordinator(tab: BrowserTab) -> BrowserWebView.Coordinator {
        BrowserWebView(
            tab: .constant(tab),
            command: nil,
            adBlockingMode: .enabled,
            automationRequest: nil,
            navigationGeneration: 0,
            onApprovedAutomationDispatch: { _, _ in false },
            onNavigationUpdate: { _ in },
            onAutomationResult: { _ in }
        ).makeCoordinator()
    }
}
