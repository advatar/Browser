import Foundation
import Security
import Testing
@testable import dBrowser

@MainActor
struct DurableStateTests {
    @MainActor private final class Records {
        var items: [BrowserLocalState.Record: Data] = [:]
        var locked = false

        func store() -> BrowserLocalState {
            BrowserLocalState(read: { self.items[$0] }, write: { key, bytes in
                guard !self.locked else { throw CocoaError(.fileWriteNoPermission) }
                self.items[key] = bytes
            })
        }

        func bridge() -> MobileRuntimeBridge {
            MobileRuntimeBridge(configuration: RuntimeBridgeConfiguration(mcpServers: []), localState: store())
        }

        func browser() -> BrowserViewModel {
            BrowserViewModel(initialURL: "https://fixture.invalid/", runtimeBridge: bridge(),
                             copilotWorkflowStore: .ephemeral(), researchLedgerStore: .ephemeral(),
                             developerWorkflowStore: .ephemeral(), smartHistoryStore: .ephemeral(),
                             llmConversationStore: .ephemeral())
        }
    }

    @Test func isolatedDeviceKeychainRoundTrip() throws {
        let service = "com.advatarsystems.dBrowser.test." + UUID().uuidString
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: BrowserLocalState.Record.servers.rawValue,
            kSecUseDataProtectionKeychain as String: true
        ]
        let store = BrowserLocalState.keychain(service: service)
        try #require(store.save(["synthetic"], to: .servers))
        defer {
            let status = SecItemDelete(query as CFDictionary)
            #expect(status == errSecSuccess)
        }
        #expect(store.save(["updated"], to: .servers))
        let restored = BrowserLocalState.keychain(service: service)
        #expect(restored.load(.servers, fallback: [String]()) == ["updated"])
    }

    @Test func explicitBookmarksSurviveRestartAndRemoval() throws {
        let records = Records()
        let first = records.browser()
        first.toggleActiveBookmark()
        let saved = try #require(first.activeBookmark)
        let second = records.browser()
        #expect(second.activeBookmark?.id == saved.id)
        second.toggleActiveBookmark()
        #expect(records.browser().activeBookmark == nil)
        for bookmark in second.bookmarks { second.removeBookmark(bookmark) }
        #expect(records.browser().bookmarks.isEmpty)
    }

    @Test func onlyInstallationSurvivesOpen() {
        let records = Records()
        let listing = A2UIAppStoreListing.walletPolicy
        let first = A2UIAppStore(localState: records.store())
        first.preview(listing)
        #expect(records.items.isEmpty)
        let date = Date(timeIntervalSince1970: 42)
        first.install(listing, installedAt: date)
        first.open(listing)
        let second = A2UIAppStore(localState: records.store())
        #expect(second.state(for: listing) == .installed(date))
        #expect(second.previewingListingID == nil)
        second.uninstall(listing)
        #expect(A2UIAppStore(localState: records.store()).installedCount == 0)
    }

    @Test func serverRestartsOfflineAndRemovalPersists() async throws {
        let records = Records()
        let bridge = records.bridge()
        let server = MCPServerConfiguration(id: "fixture", name: "Fixture", transport: .http,
                                            endpoint: "https://fixture.invalid/mcp",
                                            headersText: "X-Fixture: synthetic", enabled: true)
        _ = await bridge.updateMCPServer(server)
        let restored = records.bridge()
        let item = try #require(restored.mcpServers.first)
        #expect(item.headersText == server.headersText)
        #expect(item.status.state == .disconnected)
        #expect(records.items.keys.count == 1)
        _ = await restored.removeMCPServer(item.id)
        #expect(records.bridge().mcpServers.isEmpty)
    }

    @Test func rejectedReceiptSurvivesDisconnectWithoutWalletAuthority() async {
        let records = Records()
        let bridge = records.bridge()
        let request = WalletTransferRequest(amount: -1, destination: "", reason: "Synthetic refusal")
        let receipt = await bridge.signWalletTransfer(request)
        #expect(receipt.status == .rejected)
        _ = await bridge.disconnectWallet()
        #expect(bridge.walletPortfolio.recentReceipts == [receipt])
        let restored = records.bridge()
        #expect(!restored.walletPortfolio.isConnected)
        #expect(restored.walletPortfolio.recentReceipts == [receipt])
    }

    @Test func migrationAndCorruptOrNewerDataProtection() throws {
        let records = Records()
        let legacy = try JSONEncoder().encode(BrowserBookmark.defaults)
        records.items[.bookmarks] = legacy
        #expect(records.store().load(.bookmarks, fallback: [BrowserBookmark]()) == BrowserBookmark.defaults)
        #expect(records.items[.bookmarks] != legacy)
        for data in [Data("broken".utf8), Data(#"{"version":2,"value":[]}"#.utf8)] {
            records.items[.bookmarks] = data
            let store = records.store()
            #expect(store.load(.bookmarks, fallback: BrowserBookmark.defaults) == BrowserBookmark.defaults)
            #expect(!store.save([BrowserBookmark](), to: .bookmarks))
            #expect(records.items[.bookmarks] == data)
        }
    }

    @Test func failedWriteCannotClaimInstallationOrSave() async {
        let records = Records()
        records.locked = true
        let state = records.store()
        let apps = A2UIAppStore(localState: state)
        apps.open(.walletPolicy)
        #expect(apps.installedCount == 0)
        #expect(apps.previewingListingID == nil)
        #expect(state.unavailable.contains(.installations))
        let bridge = records.bridge()
        _ = await bridge.addMCPServer(transport: .http)
        #expect(bridge.mcpServers.isEmpty)
        #expect(records.items.isEmpty)
    }
}
