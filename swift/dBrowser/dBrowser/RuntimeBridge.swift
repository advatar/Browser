import Combine
import Foundation

enum RuntimeBridgeMode: String, Equatable {
    case native
    case gateway
    case local
    case service
    case remote
    case unavailable

    var title: String {
        switch self {
        case .native: "Native"
        case .gateway: "Gateway"
        case .local: "Local"
        case .service: "Service"
        case .remote: "Remote"
        case .unavailable: "Unavailable"
        }
    }
}

struct RuntimeFeatureState: Equatable, Identifiable {
    let feature: MobileRuntimeFeature
    var mode: RuntimeBridgeMode
    var isAvailable: Bool
    var status: String

    var id: String { feature.id }
}

struct RuntimeBridgeConfiguration: Equatable {
    static let exampleRemoteRuntimeBaseURL = URL(string: "https://storage-resolver.example")!

    var decentralizedGatewayHost: String
    var ensGatewaySuffix: String
    var walrusAggregatorBaseURL: URL
    var nativeStorageAdapters: DecentralizedStorageNativeAdapterConfiguration
    var privateOverlayAdapters: PrivateOverlayAdapterConfiguration
    var vpnClient: BuiltInVPNClientConfiguration
    var remoteRuntimeBaseURL: URL?
    var afmServices: AFMServiceEndpointConfiguration
    var openMindMemory: OpenMindMemoryEndpointConfiguration
    var llmRouter: LLMRouterEndpointConfiguration
    var llmGateway: LLMGatewayEndpointConfiguration
    var bitcoinLightClient: BitcoinLightClientEndpointConfiguration
    var evmLightClient: EVMLightClientEndpointConfiguration
    var solanaLightClient: SolanaLightClientEndpointConfiguration
    var cosmosLightClient: CosmosLightClientEndpointConfiguration
    var substrateLightClient: SubstrateLightClientEndpointConfiguration
    var avalancheLightClient: AvalancheLightClientEndpointConfiguration
    var tronLightClient: TronLightClientEndpointConfiguration
    var xrplLightClient: XRPLLightClientEndpointConfiguration
    var suiMoveLightClient: MoveLightClientEndpointConfiguration
    var aptosMoveLightClient: MoveLightClientEndpointConfiguration
    var chainTrustRegistry: ChainTrustRegistry
    var mcpServers: [MCPServerConfiguration]

    nonisolated init(
        decentralizedGatewayHost: String = "dweb.link",
        ensGatewaySuffix: String = "limo",
        walrusAggregatorBaseURL: URL = URL(string: "https://aggregator.walrus-mainnet.walrus.space")!,
        nativeStorageAdapters: DecentralizedStorageNativeAdapterConfiguration = DWebEngineManager.production.adapterConfiguration,
        privateOverlayAdapters: PrivateOverlayAdapterConfiguration = .disabled,
        vpnClient: BuiltInVPNClientConfiguration = .localDefaults,
        remoteRuntimeBaseURL: URL? = nil,
        afmServices: AFMServiceEndpointConfiguration = .local,
        openMindMemory: OpenMindMemoryEndpointConfiguration = .disabled,
        llmRouter: LLMRouterEndpointConfiguration = .local,
        llmGateway: LLMGatewayEndpointConfiguration = .disabled,
        bitcoinLightClient: BitcoinLightClientEndpointConfiguration = .disabled,
        evmLightClient: EVMLightClientEndpointConfiguration = .disabled,
        solanaLightClient: SolanaLightClientEndpointConfiguration = .disabled,
        cosmosLightClient: CosmosLightClientEndpointConfiguration = .disabled,
        substrateLightClient: SubstrateLightClientEndpointConfiguration = .disabled,
        avalancheLightClient: AvalancheLightClientEndpointConfiguration = .disabled,
        tronLightClient: TronLightClientEndpointConfiguration = .disabled,
        xrplLightClient: XRPLLightClientEndpointConfiguration = .disabled,
        suiMoveLightClient: MoveLightClientEndpointConfiguration = .disabled(chain: .suiMainnet),
        aptosMoveLightClient: MoveLightClientEndpointConfiguration = .disabled(chain: .aptosMainnet),
        chainTrustRegistry: ChainTrustRegistry = .defaultRegistry,
        mcpServers: [MCPServerConfiguration] = MCPServerConfiguration.defaultServers
    ) {
        self.decentralizedGatewayHost = decentralizedGatewayHost
        self.ensGatewaySuffix = ensGatewaySuffix
        self.walrusAggregatorBaseURL = walrusAggregatorBaseURL
        self.nativeStorageAdapters = nativeStorageAdapters
        self.privateOverlayAdapters = privateOverlayAdapters
        self.vpnClient = vpnClient
        self.remoteRuntimeBaseURL = remoteRuntimeBaseURL
        self.afmServices = afmServices
        self.openMindMemory = openMindMemory
        self.llmRouter = llmRouter
        self.llmGateway = llmGateway
        self.bitcoinLightClient = bitcoinLightClient
        self.evmLightClient = evmLightClient
        self.solanaLightClient = solanaLightClient
        self.cosmosLightClient = cosmosLightClient
        self.substrateLightClient = substrateLightClient
        self.avalancheLightClient = avalancheLightClient
        self.tronLightClient = tronLightClient
        self.xrplLightClient = xrplLightClient
        self.suiMoveLightClient = suiMoveLightClient
        self.aptosMoveLightClient = aptosMoveLightClient
        self.chainTrustRegistry = chainTrustRegistry
        self.mcpServers = mcpServers
    }
}

enum RuntimeResolutionSource: String, Equatable {
    case web
    case ipfsGateway
    case ipnsGateway
    case ensGateway
    case decentralizedStorageGateway
    case decentralizedStorageNativeAdapter
    case decentralizedStorageResolverRequired
    case privateOverlayLocalAdapter
    case privateOverlayAdapterRequired
    case remoteRuntime
    case unsupported
}

struct RuntimeBridgeResolution: Equatable {
    let originalInput: String
    let resolvedURLString: String?
    let source: RuntimeResolutionSource
    let message: String?
    let isContentLoadable: Bool
    let contentAccess: DecentralizedStorageContentAccessState?

    init(
        originalInput: String,
        resolvedURLString: String?,
        source: RuntimeResolutionSource,
        message: String?,
        isContentLoadable: Bool? = nil,
        contentAccess: DecentralizedStorageContentAccessState? = nil
    ) {
        self.originalInput = originalInput
        self.resolvedURLString = resolvedURLString
        self.source = source
        self.message = message
        self.isContentLoadable = isContentLoadable ?? (resolvedURLString != nil)
        self.contentAccess = contentAccess
    }
}

struct CopilotRunRequest: Equatable {
    var prompt: String
    var pageURLString: String?
    var pageSnapshotAttachment: LLMPageSnapshotAttachment?
    var relatedSnapshotAttachments: [LLMPageSnapshotAttachment]
    var preferredAFMPackID: String?
    var preferredModelID: String?
    var conversationID: UUID?
    var runID: UUID?
    var renderedConversationContext: LLMRenderedConversationContext?
    var memoryRecall: OpenMindMemoryRecallResult?

    init(
        prompt: String,
        pageURLString: String? = nil,
        pageSnapshot: PageSnapshot? = nil,
        relatedPageSnapshots: [PageSnapshot] = [],
        preferredAFMPackID: String? = nil,
        preferredModelID: String? = nil,
        conversationID: UUID? = nil,
        runID: UUID? = nil,
        renderedConversationContext: LLMRenderedConversationContext? = nil,
        memoryRecall: OpenMindMemoryRecallResult? = nil
    ) {
        self.prompt = prompt
        self.pageURLString = LLMPageContextSanitizer.sanitizedURLString(pageURLString)
        self.pageSnapshotAttachment = pageSnapshot.map(LLMPageSnapshotAttachment.init(snapshot:))
        self.relatedSnapshotAttachments = relatedPageSnapshots
            .prefix(LLMRelatedPageSnapshotPolicy.maximumSnapshots)
            .map {
                LLMPageSnapshotAttachment(
                    snapshot: $0,
                    excerptCharacterLimit: LLMRelatedPageSnapshotPolicy.excerptCharacterLimit
                )
            }
        self.preferredAFMPackID = preferredAFMPackID
        self.preferredModelID = preferredModelID
        self.conversationID = conversationID
        self.runID = runID
        self.renderedConversationContext = renderedConversationContext
        self.memoryRecall = memoryRecall
    }
}

enum CopilotRunTransport: String, Equatable, Sendable {
    case buffered
    case streaming
}

typealias CopilotTextDeltaHandler = @MainActor @Sendable (String) -> Void

struct CopilotRunResult: Equatable, Identifiable {
    let id: UUID
    let title: String
    let summary: String
    let suggestions: [String]
    let ranAt: Date
    let mode: RuntimeBridgeMode
    let afmInstall: AFMNodeInstallResult?
    let afmNodeTask: AFMNodeTaskResult?
    let llmRouterResponse: LLMRouterCompletionResponse?
    let llmGatewayResponse: LLMGatewayCompletionResponse?
    let chainTrustUpdate: ChainTrustStatus?
    let usageProviderKey: String?
    let executionFailureMessage: String?
    let transport: CopilotRunTransport

    init(
        id: UUID = UUID(),
        title: String,
        summary: String,
        suggestions: [String],
        ranAt: Date = Date(),
        mode: RuntimeBridgeMode,
        afmInstall: AFMNodeInstallResult? = nil,
        afmNodeTask: AFMNodeTaskResult? = nil,
        llmRouterResponse: LLMRouterCompletionResponse? = nil,
        llmGatewayResponse: LLMGatewayCompletionResponse? = nil,
        chainTrustUpdate: ChainTrustStatus? = nil,
        usageProviderKey: String? = nil,
        executionFailureMessage: String? = nil,
        transport: CopilotRunTransport = .buffered
    ) {
        self.id = id
        self.title = title
        self.summary = summary
        self.suggestions = suggestions
        self.ranAt = ranAt
        self.mode = mode
        self.afmInstall = afmInstall
        self.afmNodeTask = afmNodeTask
        self.llmRouterResponse = llmRouterResponse
        self.llmGatewayResponse = llmGatewayResponse
        self.chainTrustUpdate = chainTrustUpdate
        self.usageProviderKey = usageProviderKey
        self.executionFailureMessage = executionFailureMessage
        self.transport = transport
    }
}

struct WalletBridgeInfo: Equatable {
    var isConnected: Bool
    var address: String?
    var network: String
    var policy: String
    var activeChainRef: String
    var explorerURLString: String?
    var productionSigningStatus: String

    static let disconnected = WalletBridgeInfo(
        isConnected: false,
        address: nil,
        network: "iOS local policy",
        policy: "Create an embedded wallet or connect an external wallet before signing or spending.",
        activeChainRef: "ethereum-mainnet",
        explorerURLString: nil,
        productionSigningStatus: "Production signing adapters are not configured."
    )
}

struct WalletSpendRequest: Equatable {
    var amount: Decimal
    var currency: String
    var destination: String
    var reason: String
}

struct WalletSpendDecision: Equatable {
    enum Status: String, Equatable {
        case approved
        case needsApproval
        case rejected
    }

    var status: Status
    var reason: String
}

struct DownloadBridgeItem: Equatable, Identifiable {
    enum State: String, Equatable {
        case queued
        case downloading
        case completed
        case cancelled
        case failed
    }

    let id: UUID
    var urlString: String
    var fileName: String
    var state: State
    var progress: Double
    var localURL: URL?
    var errorMessage: String?

    init(
        id: UUID = UUID(),
        urlString: String,
        fileName: String,
        state: State,
        progress: Double = 0,
        localURL: URL? = nil,
        errorMessage: String? = nil
    ) {
        self.id = id
        self.urlString = urlString
        self.fileName = fileName
        self.state = state
        self.progress = progress
        self.localURL = localURL
        self.errorMessage = errorMessage
    }
}

@MainActor
protocol RuntimeBridge: AnyObject {
    var featureStates: [RuntimeFeatureState] { get }
    var privateOverlayRuntimeSnapshot: PrivateOverlayRuntimeSnapshot { get }
    var privateOverlayManagedRuntimeSnapshot: PrivateOverlayManagedRuntimeSnapshot { get }
    var walletInfo: WalletBridgeInfo { get }
    var walletPortfolio: WalletPortfolioSnapshot { get }
    var downloadItems: [DownloadBridgeItem] { get }
    var mcpServers: [MCPServerConfiguration] { get }
    var afmTrainingJobs: [AFMExpertTrainingJob] { get }
    var latestAFMA2ACallResult: AFMA2ACallResult? { get }

    func refreshStatus() async -> [RuntimeFeatureState]
    func resolve(_ rawInput: String) async -> RuntimeBridgeResolution
    func launchPrivateOverlayRuntime(_ network: PrivateOverlayNetwork) async -> PrivateOverlayManagedRuntimeStatus
    func stopPrivateOverlayRuntime(_ network: PrivateOverlayNetwork) async -> PrivateOverlayManagedRuntimeStatus
    func runCopilot(_ request: CopilotRunRequest) async -> CopilotRunResult
    func runCopilot(
        _ request: CopilotRunRequest,
        onTextDelta: @escaping CopilotTextDeltaHandler
    ) async -> CopilotRunResult
    func refreshLLMGatewayTokenPackages() async -> LLMGatewayServiceSnapshot
    func purchaseLLMGatewayTokens(
        package: LLMGatewayTokenPackage,
        paymentPayload: X402PaymentPayload
    ) async throws -> LLMGatewayTokenPurchaseReceipt
    func createAFMExpertTrainingJob(_ request: AFMExpertTrainingRequest) async -> AFMExpertTrainingJob
    func publishAFMExpertTrainingJob(_ id: UUID) async -> AFMExpertTrainingJob?
    func callAFMPeerExpert(_ request: AFMA2ACallRequest) async -> AFMA2ACallResult
    func createEmbeddedWallet(label: String) async -> WalletBridgeInfo
    func connectWallet() async -> WalletBridgeInfo
    func disconnectWallet() async -> WalletBridgeInfo
    func switchWalletNetwork(_ chainRef: String) async -> WalletBridgeInfo
    func evaluateSpend(_ request: WalletSpendRequest) async -> WalletSpendDecision
    func previewWalletTransfer(_ request: WalletTransferRequest) async -> WalletTransferPreview
    func signWalletTransfer(_ request: WalletTransferRequest) async -> WalletTransferReceipt
    func blockchainHostContract(for principal: LocalCapabilityPrincipal, grant: BlockchainCapabilityGrant) -> BlockchainHostContract
    func prepareWalletTransaction(_ request: WalletTransferRequest, principal: LocalCapabilityPrincipal, grant: BlockchainCapabilityGrant) async -> WalletPreparedTransaction
    func simulateWalletTransaction(_ prepared: WalletPreparedTransaction) async -> WalletTransactionSimulation
    func requestWalletSignature(_ prepared: WalletPreparedTransaction, grant: BlockchainCapabilityGrant) async -> WalletTransferReceipt
    func requestWalletBroadcast(_ receipt: WalletTransferReceipt, principal: LocalCapabilityPrincipal, grant: BlockchainCapabilityGrant) async -> WalletBroadcastResult
    func explorerURL(for target: BlockchainExplorerTarget) -> URL?
    func updateMCPServer(_ server: MCPServerConfiguration) async -> [MCPServerConfiguration]
    func addMCPServer(transport: MCPServerTransport) async -> MCPServerConfiguration
    func removeMCPServer(_ id: String) async -> [MCPServerConfiguration]
    func connectMCPServer(_ id: String) async -> MCPServerConfiguration?
    func disconnectMCPServer(_ id: String) async -> MCPServerConfiguration?
    func startDownload(_ url: URL, autoStart: Bool) async -> DownloadBridgeItem
    func cancelDownload(_ id: UUID) async -> DownloadBridgeItem?
}

extension RuntimeBridge {
    /// Compatibility implementation for buffered bridges. It deliberately
    /// emits no synthetic deltas; callers receive the original completed run.
    func runCopilot(
        _ request: CopilotRunRequest,
        onTextDelta: @escaping CopilotTextDeltaHandler
    ) async -> CopilotRunResult {
        await runCopilot(request)
    }
}

@MainActor
final class MobileRuntimeBridge: ObservableObject, RuntimeBridge {
    @Published private(set) var featureStates: [RuntimeFeatureState]
    @Published private(set) var privateOverlayRuntimeSnapshot: PrivateOverlayRuntimeSnapshot
    @Published private(set) var privateOverlayManagedRuntimeSnapshot: PrivateOverlayManagedRuntimeSnapshot
    @Published private(set) var walletInfo: WalletBridgeInfo
    @Published private(set) var walletPortfolio: WalletPortfolioSnapshot = .disconnected
    @Published private(set) var downloadItems: [DownloadBridgeItem] = []
    @Published private(set) var mcpServers: [MCPServerConfiguration]
    @Published private(set) var afmTrainingJobs: [AFMExpertTrainingJob] = []
    @Published private(set) var latestAFMA2ACallResult: AFMA2ACallResult?
    @Published private(set) var latestLLMGatewayTokenPurchase: LLMGatewayTokenPurchaseReceipt?

    private let configuration: RuntimeBridgeConfiguration
    private let explorerCatalog: BlockchainExplorerCatalog = .default
    private let afmServicesClient: AFMServicesClient
    private let llmRouterServiceClient: LLMRouterServiceClient
    private let llmGatewayServiceClient: any LLMGatewayServicing
    private let bitcoinLightClientServiceClient: BitcoinLightClientServiceClient
    private let evmLightClientServiceClient: EVMLightClientServiceClient
    private let solanaLightClientServiceClient: SolanaLightClientServiceClient
    private let cosmosLightClientServiceClient: CosmosLightClientServiceClient
    private let substrateLightClientServiceClient: SubstrateLightClientServiceClient
    private let avalancheLightClientServiceClient: AvalancheLightClientServiceClient
    private let tronLightClientServiceClient: TronLightClientServiceClient
    private let xrplLightClientServiceClient: XRPLLightClientServiceClient
    private let suiMoveLightClientServiceClient: MoveLightClientServiceClient
    private let aptosMoveLightClientServiceClient: MoveLightClientServiceClient
    private let privateOverlayHealthChecker: any PrivateOverlayRuntimeHealthChecking
    private let privateOverlayRuntimeManager: any PrivateOverlayRuntimeManaging
    @Published private(set) var afmServiceSnapshot: AFMServiceSnapshot = .unknown
    @Published private(set) var llmRouterServiceSnapshot: LLMRouterServiceSnapshot = .unknown
    @Published private(set) var llmGatewayServiceSnapshot: LLMGatewayServiceSnapshot = .unknown
    @Published private(set) var bitcoinLightClientSnapshot: BitcoinLightClientServiceSnapshot = .fallback(
        network: .mainnet,
        lastError: "Bitcoin light-client service not checked yet."
    )
    @Published private(set) var evmLightClientSnapshot: EVMLightClientServiceSnapshot = .fallback(
        chain: .ethereumMainnet,
        lastError: "Ethereum/EVM light-client service not checked yet."
    )
    @Published private(set) var solanaLightClientSnapshot: SolanaLightClientServiceSnapshot = .fallback(
        cluster: .mainnetBeta,
        lastError: "Solana light-client service not checked yet."
    )
    @Published private(set) var cosmosLightClientSnapshot: CosmosLightClientServiceSnapshot = .fallback(
        chain: .cosmosHub,
        lastError: "Cosmos/Tendermint light-client service not checked yet."
    )
    @Published private(set) var substrateLightClientSnapshot: SubstrateLightClientServiceSnapshot = .fallback(
        chain: .polkadot,
        lastError: "Polkadot/Substrate light-client service not checked yet."
    )
    @Published private(set) var avalancheLightClientSnapshot: AvalancheLightClientServiceSnapshot = .fallback(
        network: .cChain,
        lastError: "Avalanche light-client service not checked yet."
    )
    @Published private(set) var tronLightClientSnapshot: TronLightClientServiceSnapshot = .fallback(
        network: .mainnet,
        lastError: "TRON light-client service not checked yet."
    )
    @Published private(set) var xrplLightClientSnapshot: XRPLLightClientServiceSnapshot = .fallback(
        network: .mainnet,
        lastError: "XRPL light-client service not checked yet."
    )
    @Published private(set) var suiMoveLightClientSnapshot: MoveLightClientServiceSnapshot = .fallback(
        chain: .suiMainnet,
        lastError: "Sui Move light-client service not checked yet."
    )
    @Published private(set) var aptosMoveLightClientSnapshot: MoveLightClientServiceSnapshot = .fallback(
        chain: .aptosMainnet,
        lastError: "Aptos Move light-client service not checked yet."
    )
    @Published private(set) var chainTrustSnapshot: ChainTrustRegistry
    weak var localChatExecutor: (any LocalChatExecuting)?
    var selectedLocalTarget: LocalChatTarget?
    private let walletSeedStore: any WalletSeedProviding
    private static let embeddedWalletSeedAccount = "embedded-browser-wallet"
    private var retainedEmbeddedWalletProfile: EmbeddedWalletProfile?
    private var downloadTasks: [UUID: Task<Void, Never>] = [:]

    convenience init() {
        self.init(
            configuration: RuntimeBridgeConfiguration(
                llmGateway: .fromEnvironmentOrDisabled()
            )
        )
    }

    init(
        configuration: RuntimeBridgeConfiguration,
        afmServicesClient: AFMServicesClient? = nil,
        llmRouterServiceClient: LLMRouterServiceClient? = nil,
        llmGatewayServiceClient: (any LLMGatewayServicing)? = nil,
        bitcoinLightClientServiceClient: BitcoinLightClientServiceClient? = nil,
        evmLightClientServiceClient: EVMLightClientServiceClient? = nil,
        solanaLightClientServiceClient: SolanaLightClientServiceClient? = nil,
        cosmosLightClientServiceClient: CosmosLightClientServiceClient? = nil,
        substrateLightClientServiceClient: SubstrateLightClientServiceClient? = nil,
        avalancheLightClientServiceClient: AvalancheLightClientServiceClient? = nil,
        tronLightClientServiceClient: TronLightClientServiceClient? = nil,
        xrplLightClientServiceClient: XRPLLightClientServiceClient? = nil,
        suiMoveLightClientServiceClient: MoveLightClientServiceClient? = nil,
        aptosMoveLightClientServiceClient: MoveLightClientServiceClient? = nil,
        privateOverlayHealthChecker: (any PrivateOverlayRuntimeHealthChecking)? = nil,
        privateOverlayRuntimeManager: (any PrivateOverlayRuntimeManaging)? = nil,
        walletSeedStore: any WalletSeedProviding = KeychainWalletSeedStore()
    ) {
        self.walletSeedStore = walletSeedStore
        self.configuration = configuration
        self.afmServicesClient = afmServicesClient ?? AFMServicesClient(configuration: configuration.afmServices)
        self.llmRouterServiceClient = llmRouterServiceClient ?? LLMRouterServiceClient(configuration: configuration.llmRouter)
        self.llmGatewayServiceClient = llmGatewayServiceClient ?? LLMGatewayServiceClient(configuration: configuration.llmGateway)
        self.bitcoinLightClientServiceClient = bitcoinLightClientServiceClient ?? BitcoinLightClientServiceClient(configuration: configuration.bitcoinLightClient)
        self.evmLightClientServiceClient = evmLightClientServiceClient ?? EVMLightClientServiceClient(configuration: configuration.evmLightClient)
        self.solanaLightClientServiceClient = solanaLightClientServiceClient ?? SolanaLightClientServiceClient(configuration: configuration.solanaLightClient)
        self.cosmosLightClientServiceClient = cosmosLightClientServiceClient ?? CosmosLightClientServiceClient(configuration: configuration.cosmosLightClient)
        self.substrateLightClientServiceClient = substrateLightClientServiceClient ?? SubstrateLightClientServiceClient(configuration: configuration.substrateLightClient)
        self.avalancheLightClientServiceClient = avalancheLightClientServiceClient ?? AvalancheLightClientServiceClient(configuration: configuration.avalancheLightClient)
        self.tronLightClientServiceClient = tronLightClientServiceClient ?? TronLightClientServiceClient(configuration: configuration.tronLightClient)
        self.xrplLightClientServiceClient = xrplLightClientServiceClient ?? XRPLLightClientServiceClient(configuration: configuration.xrplLightClient)
        self.suiMoveLightClientServiceClient = suiMoveLightClientServiceClient ?? MoveLightClientServiceClient(configuration: configuration.suiMoveLightClient)
        self.aptosMoveLightClientServiceClient = aptosMoveLightClientServiceClient ?? MoveLightClientServiceClient(configuration: configuration.aptosMoveLightClient)
        self.privateOverlayHealthChecker = privateOverlayHealthChecker ?? URLSessionPrivateOverlayRuntimeHealthChecker()
        self.privateOverlayRuntimeManager = privateOverlayRuntimeManager ?? LocalPrivateOverlayRuntimeManager()
        let initialMCPServers = configuration.mcpServers.map(\.sanitizedForSave)
        let initialPrivateOverlaySnapshot = PrivateOverlayRuntimeSnapshot.unchecked(configuration: configuration.privateOverlayAdapters)
        let initialManagedPrivateOverlaySnapshot = PrivateOverlayManagedRuntimeSnapshot.empty
        self.chainTrustSnapshot = configuration.chainTrustRegistry
        self.mcpServers = initialMCPServers
        self.privateOverlayRuntimeSnapshot = initialPrivateOverlaySnapshot
        self.privateOverlayManagedRuntimeSnapshot = initialManagedPrivateOverlaySnapshot
        self.bitcoinLightClientSnapshot = .fallback(
            network: configuration.bitcoinLightClient.network,
            lastError: "Bitcoin light-client service not checked yet."
        )
        self.evmLightClientSnapshot = .fallback(
            chain: configuration.evmLightClient.chain,
            lastError: "Ethereum/EVM light-client service not checked yet."
        )
        self.solanaLightClientSnapshot = .fallback(
            cluster: configuration.solanaLightClient.cluster,
            lastError: "Solana light-client service not checked yet."
        )
        self.cosmosLightClientSnapshot = .fallback(
            chain: configuration.cosmosLightClient.chain,
            lastError: "Cosmos/Tendermint light-client service not checked yet."
        )
        self.substrateLightClientSnapshot = .fallback(
            chain: configuration.substrateLightClient.chain,
            lastError: "Polkadot/Substrate light-client service not checked yet."
        )
        self.avalancheLightClientSnapshot = .fallback(
            network: configuration.avalancheLightClient.network,
            lastError: "Avalanche light-client service not checked yet."
        )
        self.tronLightClientSnapshot = .fallback(
            network: configuration.tronLightClient.network,
            lastError: "TRON light-client service not checked yet."
        )
        self.xrplLightClientSnapshot = .fallback(
            network: configuration.xrplLightClient.network,
            lastError: "XRPL light-client service not checked yet."
        )
        self.suiMoveLightClientSnapshot = .fallback(
            chain: configuration.suiMoveLightClient.chain,
            lastError: "Sui Move light-client service not checked yet."
        )
        self.aptosMoveLightClientSnapshot = .fallback(
            chain: configuration.aptosMoveLightClient.chain,
            lastError: "Aptos Move light-client service not checked yet."
        )
        self.featureStates = Self.makeFeatureStates(
            configuration: configuration,
            privateOverlayRuntimeSnapshot: initialPrivateOverlaySnapshot,
            privateOverlayManagedRuntimeSnapshot: initialManagedPrivateOverlaySnapshot,
            afmSnapshot: .unknown,
            llmRouterSnapshot: .unknown,
            llmGatewaySnapshot: .unknown,
            chainTrustSnapshot: configuration.chainTrustRegistry,
            mcpServers: initialMCPServers
        )
        self.walletInfo = .disconnected
        self.walletPortfolio = .disconnected.withChainTrust(configuration.chainTrustRegistry)
        refreshWalletFeatureState()
    }

    func refreshStatus() async -> [RuntimeFeatureState] {
        async let afmSnapshot = afmServicesClient.snapshot()
        async let llmRouterSnapshot = llmRouterServiceClient.snapshot()
        async let bitcoinSnapshot = bitcoinLightClientServiceClient.snapshot()
        async let evmSnapshot = evmLightClientServiceClient.snapshot()
        async let solanaSnapshot = solanaLightClientServiceClient.snapshot()
        async let cosmosSnapshot = cosmosLightClientServiceClient.snapshot()
        async let substrateSnapshot = substrateLightClientServiceClient.snapshot()
        async let avalancheSnapshot = avalancheLightClientServiceClient.snapshot()
        async let tronSnapshot = tronLightClientServiceClient.snapshot()
        async let xrplSnapshot = xrplLightClientServiceClient.snapshot()
        async let suiMoveSnapshot = suiMoveLightClientServiceClient.snapshot()
        async let aptosMoveSnapshot = aptosMoveLightClientServiceClient.snapshot()
        async let managedPrivateOverlaySnapshot = privateOverlayRuntimeManager.snapshot(configuration: configuration.privateOverlayAdapters)
        let gatewaySnapshot = await llmGatewayServiceClient.snapshot()
        afmServiceSnapshot = await afmSnapshot
        llmRouterServiceSnapshot = await llmRouterSnapshot
        llmGatewayServiceSnapshot = gatewaySnapshot
        bitcoinLightClientSnapshot = await bitcoinSnapshot
        evmLightClientSnapshot = await evmSnapshot
        solanaLightClientSnapshot = await solanaSnapshot
        cosmosLightClientSnapshot = await cosmosSnapshot
        substrateLightClientSnapshot = await substrateSnapshot
        avalancheLightClientSnapshot = await avalancheSnapshot
        tronLightClientSnapshot = await tronSnapshot
        xrplLightClientSnapshot = await xrplSnapshot
        suiMoveLightClientSnapshot = await suiMoveSnapshot
        aptosMoveLightClientSnapshot = await aptosMoveSnapshot
        privateOverlayManagedRuntimeSnapshot = await managedPrivateOverlaySnapshot
        privateOverlayRuntimeSnapshot = await PrivateOverlayRuntimeSnapshot.checking(
            configuration: configuration.privateOverlayAdapters,
            healthChecker: privateOverlayHealthChecker,
            managedRuntimes: privateOverlayManagedRuntimeSnapshot
        )
        _ = chainTrustSnapshot.recordBitcoinLightClientSnapshot(bitcoinLightClientSnapshot)
        _ = chainTrustSnapshot.recordEVMLightClientSnapshot(evmLightClientSnapshot)
        _ = chainTrustSnapshot.recordSolanaLightClientSnapshot(solanaLightClientSnapshot)
        _ = chainTrustSnapshot.recordCosmosLightClientSnapshot(cosmosLightClientSnapshot)
        _ = chainTrustSnapshot.recordSubstrateLightClientSnapshot(substrateLightClientSnapshot)
        _ = chainTrustSnapshot.recordAvalancheLightClientSnapshot(avalancheLightClientSnapshot)
        _ = chainTrustSnapshot.recordTronLightClientSnapshot(tronLightClientSnapshot)
        _ = chainTrustSnapshot.recordXRPLLightClientSnapshot(xrplLightClientSnapshot)
        _ = chainTrustSnapshot.recordMoveLightClientSnapshot(suiMoveLightClientSnapshot)
        _ = chainTrustSnapshot.recordMoveLightClientSnapshot(aptosMoveLightClientSnapshot)
        walletPortfolio = walletPortfolio.withChainTrust(chainTrustSnapshot)
        featureStates = Self.makeFeatureStates(
            configuration: configuration,
            privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
            privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
            afmSnapshot: afmServiceSnapshot,
            llmRouterSnapshot: llmRouterServiceSnapshot,
            llmGatewaySnapshot: llmGatewayServiceSnapshot,
            chainTrustSnapshot: chainTrustSnapshot,
            mcpServers: mcpServers
        )
        refreshWalletFeatureState()
        refreshAFMTrainingFeatureState()
        return featureStates
    }

    func launchPrivateOverlayRuntime(_ network: PrivateOverlayNetwork) async -> PrivateOverlayManagedRuntimeStatus {
        let status = await privateOverlayRuntimeManager.start(
            network: network,
            configuration: configuration.privateOverlayAdapters
        )
        await refreshPrivateOverlayRuntimeState()
        return status
    }

    func stopPrivateOverlayRuntime(_ network: PrivateOverlayNetwork) async -> PrivateOverlayManagedRuntimeStatus {
        let status = await privateOverlayRuntimeManager.stop(
            network: network,
            configuration: configuration.privateOverlayAdapters
        )
        await refreshPrivateOverlayRuntimeState()
        return status
    }

    private func refreshPrivateOverlayRuntimeState() async {
        privateOverlayManagedRuntimeSnapshot = await privateOverlayRuntimeManager.snapshot(
            configuration: configuration.privateOverlayAdapters
        )
        privateOverlayRuntimeSnapshot = await PrivateOverlayRuntimeSnapshot.checking(
            configuration: configuration.privateOverlayAdapters,
            healthChecker: privateOverlayHealthChecker,
            managedRuntimes: privateOverlayManagedRuntimeSnapshot
        )
        featureStates = Self.makeFeatureStates(
            configuration: configuration,
            privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
            privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
            afmSnapshot: afmServiceSnapshot,
            llmRouterSnapshot: llmRouterServiceSnapshot,
            llmGatewaySnapshot: llmGatewayServiceSnapshot,
            chainTrustSnapshot: chainTrustSnapshot,
            mcpServers: mcpServers
        )
        refreshWalletFeatureState()
    }

    func refreshLLMGatewayTokenPackages() async -> LLMGatewayServiceSnapshot {
        let snapshot = await llmGatewayServiceClient.snapshot()
        llmGatewayServiceSnapshot = snapshot
        featureStates = Self.makeFeatureStates(
            configuration: configuration,
            privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
            privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
            afmSnapshot: afmServiceSnapshot,
            llmRouterSnapshot: llmRouterServiceSnapshot,
            llmGatewaySnapshot: snapshot,
            chainTrustSnapshot: chainTrustSnapshot,
            mcpServers: mcpServers
        )
        refreshWalletFeatureState()
        return snapshot
    }

    func purchaseLLMGatewayTokens(
        package: LLMGatewayTokenPackage,
        paymentPayload: X402PaymentPayload
    ) async throws -> LLMGatewayTokenPurchaseReceipt {
        let receipt = try await llmGatewayServiceClient.purchaseTokens(
            package: package,
            paymentPayload: paymentPayload
        )
        latestLLMGatewayTokenPurchase = receipt
        llmGatewayServiceSnapshot = await llmGatewayServiceClient.snapshot()
        featureStates = Self.makeFeatureStates(
            configuration: configuration,
            privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
            privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
            afmSnapshot: afmServiceSnapshot,
            llmRouterSnapshot: llmRouterServiceSnapshot,
            llmGatewaySnapshot: llmGatewayServiceSnapshot,
            chainTrustSnapshot: chainTrustSnapshot,
            mcpServers: mcpServers
        )
        refreshWalletFeatureState()
        return receipt
    }

    func resolve(_ rawInput: String) async -> RuntimeBridgeResolution {
        let input = rawInput.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !input.isEmpty else {
            return RuntimeBridgeResolution(
                originalInput: rawInput,
                resolvedURLString: nil,
                source: .unsupported,
                message: "Enter an address before asking the runtime bridge to resolve it."
            )
        }

        if let network = PrivateOverlayNetwork.profile(forInput: input) {
            return privateOverlayResolution(network: network, originalInput: input)
        }

        if let url = URL(string: input), let scheme = url.scheme?.lowercased() {
            switch scheme {
            case "http", "https":
                return RuntimeBridgeResolution(
                    originalInput: input,
                    resolvedURLString: url.absoluteString,
                    source: .web,
                    message: nil
                )
            case "ipfs":
                return decentralizedResolution(namespace: "ipfs", url: url, originalInput: input)
            case "ipns":
                return decentralizedResolution(namespace: "ipns", url: url, originalInput: input)
            case "ens":
                return ensResolution(url: url, originalInput: input)
            default:
                if let profile = DecentralizedStorageNetwork.profile(forScheme: scheme) {
                    return decentralizedStorageResolution(profile: profile, url: url, originalInput: input)
                }

                return RuntimeBridgeResolution(
                    originalInput: input,
                    resolvedURLString: nil,
                    source: .unsupported,
                    message: "No iOS runtime bridge is registered for \(scheme): URI addresses."
                )
            }
        }

        if let network = PrivateOverlayNetwork.profile(forInput: input) {
            return privateOverlayResolution(network: network, originalInput: input)
        }

        if Self.isDecentralizedName(input), let resolvedURL = ensGatewayURL(name: input) {
            return RuntimeBridgeResolution(
                originalInput: input,
                resolvedURLString: resolvedURL.absoluteString,
                source: .ensGateway,
                message: "Resolved ENS-compatible name through the iOS gateway bridge."
            )
        }

        return RuntimeBridgeResolution(
            originalInput: input,
            resolvedURLString: nil,
            source: .unsupported,
            message: "The runtime bridge handles web, IPFS, IPNS, ENS, decentralized storage URIs, Copilot, wallet, and download actions."
        )
    }

    func runCopilot(_ request: CopilotRunRequest) async -> CopilotRunResult {
        await runCopilot(request, onTextDelta: { _ in })
    }

    func runCopilot(
        _ request: CopilotRunRequest,
        onTextDelta: @escaping CopilotTextDeltaHandler
    ) async -> CopilotRunResult {
        let prompt = request.prompt.trimmingCharacters(in: .whitespacesAndNewlines)
        let target = request.pageURLString?.trimmingCharacters(in: .whitespacesAndNewlines)
        let page = target?.isEmpty == false ? target! : "the active page"
        let task = prompt.isEmpty ? "Assist with the current browsing task." : prompt
        let adapterPrompt = request.renderedConversationContext?.prompt ?? task
        let snapshotContext = request.pageSnapshotAttachment.map { snapshot in
            " Snapshot includes \(snapshot.textCharacterCount) text characters, \(snapshot.linkCount) links, and \(snapshot.formControlCount) form controls."
        } ?? ""
        let relatedSnapshotContext = request.relatedSnapshotAttachments.isEmpty
            ? ""
            : " Related context includes \(request.relatedSnapshotAttachments.count) explicitly selected page snapshot\(request.relatedSnapshotAttachments.count == 1 ? "" : "s") with \(request.relatedSnapshotAttachments.reduce(0) { $0 + $1.textCharacterCount }) text characters."
        let conversationContext = request.renderedConversationContext.map { rendered in
            let compression = rendered.wasCompressed ? " with compressed prior context" : ""
            return " Conversation \(request.conversationID?.uuidString ?? "context") rendered \(rendered.estimatedPromptTokens) prompt tokens\(compression)."
        } ?? ""
        let memoryIDs = request.renderedConversationContext.map {
            LLMMemoryContextPolicy.boundedIDs(from: $0.memoryContextIDs)
        }
            ?? request.memoryRecall.map { LLMMemoryContextPolicy.boundedIDs(from: $0.memories) }
            ?? []
        let memoryContext = request.memoryRecall.map { recall in
            recall.memories.isEmpty ? " No governed memory context was approved." : " OpenMind approved \(recall.memories.count) governed memory item\(recall.memories.count == 1 ? "" : "s")."
        } ?? ""
        let snapshotCommitment = request.pageSnapshotAttachment?.commitment
        let permitsAFMServiceExecution = request.preferredModelID == nil
            || request.preferredModelID == LLMModelRegistry.afMarketRouterID
        let contextBoundaryMessage: String? = {
            guard !permitsAFMServiceExecution else {
                return nil
            }
            switch request.preferredModelID {
            case LLMModelRegistry.localGemmaID:
                return "The Copilot request stayed inside the selected on-device model boundary; AFMarket fallback was not attempted."
            case LLMModelRegistry.llmRouterAppleFoundationID:
                return "The Copilot request stayed inside the selected no-egress LLM Router boundary; AFMarket fallback was not attempted."
            case LLMModelRegistry.llmGatewayID:
                return "The Copilot request stayed inside the selected LLM Gateway boundary; AFMarket fallback was not attempted."
            default:
                return "Copilot context was not sent to AFMarket because the selected model boundary is not an AFMarket route."
            }
        }()
        var llmRouterFailureMessage: String?
        var llmGatewayFailureMessage: String?

        if request.preferredModelID == LLMModelRegistry.llmRouterAppleFoundationID {
            do {
                let routerSnapshot = await llmRouterServiceClient.snapshot()
                llmRouterServiceSnapshot = routerSnapshot
                featureStates = Self.makeFeatureStates(
                    configuration: configuration,
                    privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
                    privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
                    afmSnapshot: afmServiceSnapshot,
                    llmRouterSnapshot: routerSnapshot,
                    llmGatewaySnapshot: llmGatewayServiceSnapshot,
                    chainTrustSnapshot: chainTrustSnapshot,
                    mcpServers: mcpServers
                )
                refreshWalletFeatureState()
                guard routerSnapshot.isModelAvailable(provider: .appleFoundation) else {
                    throw LLMRouterServiceClientError.invalidResponse
                }

                let completionRequest = llmRouterServiceClient.completionRequest(
                    prompt: task,
                    conversationID: request.conversationID,
                    runID: request.runID,
                    preferredModelID: request.preferredModelID,
                    pageURLString: target,
                    renderedContext: request.renderedConversationContext,
                    memoryRecall: request.memoryRecall
                )
                let routerModel = LLMModelRegistry.models(llmRouterSnapshot: routerSnapshot)
                    .first { $0.id == LLMModelRegistry.llmRouterAppleFoundationID }
                if let routerModel,
                   LLMConversationContextRenderer.estimatedTokens(for: completionRequest.prompt)
                    > LLMConversationContextRenderer.effectiveTokenBudget(for: routerModel) {
                    throw LLMRouterServiceClientError.invalidResponse
                }
                var didReceiveTextDelta = false
                let response: LLMRouterCompletionResponse
                let transport: CopilotRunTransport
                do {
                    var terminalResponse: LLMRouterCompletionResponse?
                    var terminalTransport: CopilotRunTransport = .streaming
                    for try await event in llmRouterServiceClient.streamCompletion(completionRequest) {
                        switch event {
                        case .textDelta(let delta):
                            didReceiveTextDelta = true
                            onTextDelta(delta)
                        case .completed(let completedResponse):
                            terminalResponse = completedResponse
                            terminalTransport = .streaming
                        case .bufferedCompleted(let completedResponse):
                            terminalResponse = completedResponse
                            terminalTransport = .buffered
                        }
                    }
                    guard let terminalResponse else {
                        throw LLMRouterServiceClientError.missingTerminalResponse
                    }
                    response = terminalResponse
                    transport = terminalTransport
                } catch LLMRouterServiceClientError.unsupportedStreaming where !didReceiveTextDelta {
                    response = try await llmRouterServiceClient.complete(completionRequest)
                    transport = .buffered
                }
                var suggestions = [
                    "LLM router completed with \(response.provider.rawValue) for \(page).",
                    "Router policy stayed local-first with no-egress enabled.",
                    request.renderedConversationContext == nil ? "Router received the current prompt without rendered conversation context." : "Router received rendered conversation context with \(request.renderedConversationContext?.estimatedPromptTokens ?? 0) estimated prompt tokens.",
                    memoryIDs.isEmpty ? "No governed memory IDs were sent to the router." : "Router received \(memoryIDs.count) approved governed memory citation\(memoryIDs.count == 1 ? "" : "s")."
                ]
                if !relatedSnapshotContext.isEmpty {
                    suggestions.append(relatedSnapshotContext.trimmingCharacters(in: .whitespaces))
                }
                if let usage = response.usage {
                    suggestions.append("Router usage: \(usage.promptTokens ?? 0) prompt, \(usage.completionTokens ?? 0) completion, \(usage.totalTokens ?? 0) total tokens.")
                }
                if response.toolCalls.isEmpty {
                    suggestions.append("Router proposed no tool calls.")
                } else {
                    suggestions.append("Router proposed \(response.toolCalls.count) tool call\(response.toolCalls.count == 1 ? "" : "s") for approval review.")
                    suggestions.append(contentsOf: response.toolCalls.map { "Proposed tool \($0.name) remains approval-gated." })
                }
                return CopilotRunResult(
                    title: "LLM Router Copilot",
                    summary: response.text,
                    suggestions: suggestions,
                    mode: .service,
                    llmRouterResponse: response,
                    usageProviderKey: "llm_router",
                    transport: transport
                )
            } catch {
                llmRouterFailureMessage = "LLM router unavailable for selected model: \(error.localizedDescription)."
            }
        }

        if request.preferredModelID == LLMModelRegistry.llmGatewayID {
            do {
                let gatewaySnapshot = await llmGatewayServiceClient.snapshot()
                llmGatewayServiceSnapshot = gatewaySnapshot
                featureStates = Self.makeFeatureStates(
                    configuration: configuration,
                    privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
                    privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
                    afmSnapshot: afmServiceSnapshot,
                    llmRouterSnapshot: llmRouterServiceSnapshot,
                    llmGatewaySnapshot: gatewaySnapshot,
                    chainTrustSnapshot: chainTrustSnapshot,
                    mcpServers: mcpServers
                )
                refreshWalletFeatureState()
                guard gatewaySnapshot.isModelAvailable else {
                    throw LLMGatewayServiceClientError.invalidResponse(gatewaySnapshot.serviceStatusText)
                }

                let completionRequest = llmGatewayServiceClient.completionRequest(
                    prompt: task,
                    conversationID: request.conversationID,
                    runID: request.runID,
                    pageURLString: target,
                    renderedContext: request.renderedConversationContext,
                    memoryRecall: request.memoryRecall
                )
                let gatewayModel = LLMModelRegistry.models(llmGatewaySnapshot: gatewaySnapshot)
                    .first { $0.id == LLMModelRegistry.llmGatewayID }
                if let gatewayModel,
                   LLMConversationContextRenderer.estimatedTokens(for: completionRequest.prompt)
                    > LLMConversationContextRenderer.effectiveTokenBudget(for: gatewayModel) {
                    throw LLMGatewayServiceClientError.invalidResponse(
                        "The minimized gateway prompt exceeded the selected model input budget after memory aliasing."
                    )
                }
                let response = try await llmGatewayServiceClient.complete(completionRequest)
                var suggestions = [
                    "LLM Gateway completed encrypted /v1/infer for \(page) using \(completionRequest.tokenClass.rawValue) token-class padding.",
                    request.renderedConversationContext == nil ? "Gateway received the current prompt without rendered conversation context." : "Gateway received rendered, minimized conversation context with \(request.renderedConversationContext?.estimatedPromptTokens ?? 0) estimated prompt tokens.",
                    memoryIDs.isEmpty ? "No governed memory IDs were disclosed to the gateway." : "Only approved memory-derived context was included; \(memoryIDs.count) local memory ID\(memoryIDs.count == 1 ? "" : "s") remained local.",
                    response.boundarySummary
                ]
                if !relatedSnapshotContext.isEmpty {
                    suggestions.append(relatedSnapshotContext.trimmingCharacters(in: .whitespaces))
                }
                if let usage = response.usage {
                    suggestions.append("Gateway usage: \(usage.promptTokens ?? 0) prompt, \(usage.completionTokens ?? 0) completion, \(usage.totalTokens ?? 0) total tokens.")
                }
                if let billed = response.billedTokenClass {
                    suggestions.append("Gateway billed token class: \(billed.rawValue).")
                }
                return CopilotRunResult(
                    title: "LLM Gateway Copilot",
                    summary: response.text,
                    suggestions: suggestions,
                    mode: .remote,
                    llmGatewayResponse: response,
                    usageProviderKey: "llm_gateway"
                )
            } catch {
                llmGatewayFailureMessage = "LLM Gateway unavailable for selected model: \(error.localizedDescription)."
            }
        }

        if request.preferredModelID == LLMModelRegistry.localGemmaID {
            var failureMessage = LLMModelRegistry.localMLXUnavailableReason
            if let executor = localChatExecutor, let target = selectedLocalTarget,
               target == executor.currentState.chatTarget {
                do {
                    try Task.checkCancellation()
                    let text = try await executor.completeLocalChat(adapterPrompt, target: target)
                    try Task.checkCancellation()
                    guard target == selectedLocalTarget, executor.currentState.chatTarget == target,
                          !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
                        throw URLError(.badServerResponse)
                    }
                    return CopilotRunResult(title: "On-device MLX", summary: text,
                                            suggestions: [], mode: .local, usageProviderKey: "mlx-native")
                } catch {
                    failureMessage = Task.isCancelled ? "Local inference cancelled." :
                        "Local inference failed. Refresh SwiftLM and validate the running model."
                }
            }
            return CopilotRunResult(
                title: "Local MLX unavailable",
                summary: "",
                suggestions: [
                    failureMessage,
                    contextBoundaryMessage ?? "The request stayed inside the selected on-device model boundary.",
                    "No assistant response was produced.",
                    "No alternate model provider received this request."
                ],
                mode: .local,
                executionFailureMessage: failureMessage
            )
        }

        if let contextBoundaryMessage {
            return CopilotRunResult(
                title: "Local Copilot bridge",
                summary: "Prepared a boundary-preserving Copilot run for \(page): \(task)\(snapshotContext)\(relatedSnapshotContext)\(conversationContext)\(memoryContext)",
                suggestions: [
                    llmRouterFailureMessage,
                    llmGatewayFailureMessage,
                    contextBoundaryMessage,
                    request.renderedConversationContext == nil ? "No alternate model provider received this request." : "Keep the rendered conversation ledger inside the selected model boundary.",
                    "Choose AFMarket explicitly before sharing this page context with AFMarket services."
                ].compactMap { $0 },
                mode: .local,
                executionFailureMessage: llmRouterFailureMessage ?? llmGatewayFailureMessage
            )
        }

        do {
            let snapshot = await afmServicesClient.snapshot()
            afmServiceSnapshot = snapshot
            featureStates = Self.makeFeatureStates(
                configuration: configuration,
                privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
                privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
                afmSnapshot: snapshot,
                llmRouterSnapshot: llmRouterServiceSnapshot,
                llmGatewaySnapshot: llmGatewayServiceSnapshot,
                chainTrustSnapshot: chainTrustSnapshot,
                mcpServers: mcpServers
            )
            refreshWalletFeatureState()

            let route = try await afmServicesClient.route(
                skill: "summarize",
                prompt: adapterPrompt,
                pageURLString: target,
                preferredPackID: request.preferredAFMPackID,
                pageSnapshotCommitment: snapshotCommitment,
                memoryContextIDs: memoryIDs
            )
            let selectedPackID = route.selection?.id ?? request.preferredAFMPackID
            let selectedPack = route.selection?.displayName
                ?? route.primary.map { "AFMarket node \($0.nodeID)" }
                ?? request.preferredAFMPackID
                ?? "AFM router default"
            let job = try await afmServicesClient.enqueueCopilotJob(
                prompt: adapterPrompt,
                pageURLString: target,
                selectedPackID: selectedPackID,
                preferredPackID: request.preferredAFMPackID,
                pageSnapshotCommitment: snapshotCommitment,
                memoryContextIDs: memoryIDs
            )
            var summary = "Routed \(page) through \(selectedPack) and queued pipelines job \(job.id).\(snapshotContext)\(relatedSnapshotContext)\(conversationContext)\(memoryContext)"
            if let routeRequest = route.request {
                summary += " Route contract \(route.contract) used \(routeRequest.reward) \(routeRequest.rewardToken) on \(routeRequest.chainRef)."
            }
            if let primary = route.primary {
                summary += " Lease \(primary.leaseID) assigned \(primary.nodeID)"
                if let ttl = route.leaseTTLMS {
                    summary += " for \(ttl) ms"
                }
                summary += "."
            }
            let marketplaceSummary = snapshot.marketplaceAvailable == nil
                ? ""
                : " Marketplace has \(snapshot.marketplacePacks.count) runner pack\(snapshot.marketplacePacks.count == 1 ? "" : "s")."
            var suggestions = [
                route.primary.map { "AFMarket v1 primary lease \($0.leaseID) on \($0.nodeID)." } ?? "Router selected \(selectedPack) for \(route.requestedSkill ?? "summarize").",
                "Registry has \(snapshot.registryPacks.count) pack\(snapshot.registryPacks.count == 1 ? "" : "s"), \(snapshot.registryBundles.count) bundle\(snapshot.registryBundles.count == 1 ? "" : "s"), and \(snapshot.registryExperts.count) expert\(snapshot.registryExperts.count == 1 ? "" : "s") available to the Swift shell.\(marketplaceSummary)",
                request.preferredAFMPackID.map { "Copilot requested runner pack \($0)." } ?? "Router chose the runner pack.",
                "Pipelines accepted job \(job.id) with status \(job.status)."
            ]
            if let llmRouterFailureMessage {
                suggestions.insert(llmRouterFailureMessage, at: 0)
            }
            if let llmGatewayFailureMessage {
                suggestions.insert(llmGatewayFailureMessage, at: 0)
            }
            if let routeRequest = route.request {
                suggestions.append("Route \(route.contract) used chain \(routeRequest.chainRef), reward \(routeRequest.reward) \(routeRequest.rewardToken), SLA \(routeRequest.sla.maxLatencyMS.map { "\($0) ms" } ?? "default").")
            }
            if !route.backups.isEmpty {
                suggestions.append("AFMarket retained \(route.backups.count) backup lease\(route.backups.count == 1 ? "" : "s").")
            }
            var installResult: AFMNodeInstallResult?
            var nodeTaskResult: AFMNodeTaskResult?
            var chainTrustUpdate: ChainTrustStatus?

            if snapshot.nodeAvailable, let selectedPackID {
                do {
                    let selectedPackSummary = snapshot.availablePacks.first { $0.id == selectedPackID }
                    let install = try await afmServicesClient.installPack(
                        packID: selectedPackID,
                        checksum: selectedPackSummary?.checksum,
                        bundleURL: selectedPackSummary?.bundleURL
                    )
                    let nodeTask = try await afmServicesClient.dispatchTask(
                        prompt: adapterPrompt,
                        pageURLString: target,
                        selectedPackID: selectedPackID,
                        pageSnapshotCommitment: snapshotCommitment,
                        memoryContextIDs: memoryIDs
                    )
                    installResult = install
                    nodeTaskResult = nodeTask
                    let verificationReport = nodeTask.verificationReport
                    chainTrustUpdate = recordChainTrustEvidence(from: verificationReport)
                    summary += " Node \(nodeTask.taskID) completed with \(nodeTask.attestation.mode) attestation, \(nodeTask.proof.status) proof, and \(nodeTask.settlement.status) settlement. \(verificationReport.summary)"
                    suggestions.append("Node installed \(selectedPackID) with \(install.status) status (\(install.mode)).")
                    suggestions.append("Node dispatched \(nodeTask.taskID) with \(nodeTask.attestation.mode) attestation.")
                    suggestions.append("Proof \(nodeTask.proof.proofID ?? nodeTask.proof.id ?? "local") is \(nodeTask.proof.status); settlement is \(nodeTask.settlement.status) on \(nodeTask.settlement.chainRef ?? "local-devnet").")
                    suggestions.append("Verification \(verificationReport.state.title): \(verificationReport.summary)")
                    if let chainTrustUpdate {
                        suggestions.append("Chain trust \(chainTrustUpdate.state.title): \(chainTrustUpdate.displaySummary)")
                    }
                    for check in verificationReport.checks where check.status != .passed {
                        suggestions.append("Verification check \(check.id): \(check.message)")
                    }
                } catch {
                    suggestions.append("Node agent failed install/dispatch: \(error.localizedDescription).")
                }
            } else if snapshot.nodeAvailable {
                suggestions.append("Node agent is online, but no runner pack was selected for install/dispatch.")
            } else {
                suggestions.append("Node agent unavailable; install, attestation, proof, and settlement stayed offline.")
            }

            return CopilotRunResult(
                title: "AFM service Copilot",
                summary: summary,
                suggestions: suggestions,
                mode: .service,
                afmInstall: installResult,
                afmNodeTask: nodeTaskResult,
                chainTrustUpdate: chainTrustUpdate
            )
        } catch {
            featureStates = Self.makeFeatureStates(
                configuration: configuration,
                privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
                privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
                afmSnapshot: afmServiceSnapshot,
                llmRouterSnapshot: llmRouterServiceSnapshot,
                llmGatewaySnapshot: llmGatewayServiceSnapshot,
                chainTrustSnapshot: chainTrustSnapshot,
                mcpServers: mcpServers
            )
            refreshWalletFeatureState()
            if request.preferredModelID == LLMModelRegistry.afMarketRouterID {
                let failureMessage = "AFMarket unavailable for selected model: \(error.localizedDescription)."
                return CopilotRunResult(
                    title: "AFMarket Copilot unavailable",
                    summary: "The explicitly selected AFMarket route failed before a job was accepted.",
                    suggestions: [
                        failureMessage,
                        "No alternate model provider received this request.",
                        "Retry after AFMarket router and pipelines health is restored."
                    ],
                    mode: .local,
                    executionFailureMessage: failureMessage
                )
            }
        }

        return CopilotRunResult(
            title: "Local Copilot bridge",
            summary: "Prepared a mobile Copilot run for \(page): \(task)\(snapshotContext)\(relatedSnapshotContext)\(conversationContext)\(memoryContext)",
            suggestions: [
                llmRouterFailureMessage,
                llmGatewayFailureMessage,
                request.renderedConversationContext == nil ? "Attach page text from WKWebView before model execution." : "Use the rendered conversation ledger as local model context.",
                request.memoryRecall?.decision.status == .allowed ? "Use only the approved OpenMind memory context." : "Continue without personal memory unless OpenMind grants access.",
                "Send the prepared run to the desktop or cloud runtime when configured.",
                "Keep wallet and download actions behind explicit approval."
            ].compactMap { $0 },
            mode: .local
        )
    }

    func createAFMExpertTrainingJob(_ request: AFMExpertTrainingRequest) async -> AFMExpertTrainingJob {
        var job = AFMExpertTrainingJob(request: request)
        do {
            let marketplaceJob = try await afmServicesClient.createMarketplaceTrainingJob(request)
            job = job.applyingMarketplaceJob(marketplaceJob)
        } catch AFMServicesClientError.marketplaceNotConfigured {
            job.marketplacePublishStatus = request.policy.publishToAFMarket ? "marketplace-not-configured" : "local-only"
        } catch {
            job.marketplacePublishStatus = request.policy.publishToAFMarket ? "marketplace-unavailable" : "local-only"
            job.adapterStatus = "\(job.adapterStatus) Marketplace training service unavailable; retained local draft."
        }
        afmTrainingJobs.insert(job, at: 0)
        refreshAFMTrainingFeatureState()
        return job
    }

    func publishAFMExpertTrainingJob(_ id: UUID) async -> AFMExpertTrainingJob? {
        guard let index = afmTrainingJobs.firstIndex(where: { $0.id == id }) else { return nil }
        var job = afmTrainingJobs[index]

        do {
            if job.marketplaceJobID == nil {
                let marketplaceJob = try await afmServicesClient.createMarketplaceTrainingJob(job.request)
                job = job.applyingMarketplaceJob(marketplaceJob)
            }
            guard let marketplaceJobID = job.marketplaceJobID else {
                throw AFMServicesClientError.marketplaceNotConfigured
            }
            let publishResult = try await afmServicesClient.publishMarketplaceTrainingJob(id: marketplaceJobID)
            job = job.applyingMarketplaceJob(publishResult.job)
            afmTrainingJobs[index] = job
            afmServiceSnapshot = await afmServicesClient.snapshot()
            featureStates = Self.makeFeatureStates(
                configuration: configuration,
                privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
                privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
                afmSnapshot: afmServiceSnapshot,
                llmRouterSnapshot: llmRouterServiceSnapshot,
                llmGatewaySnapshot: llmGatewayServiceSnapshot,
                chainTrustSnapshot: chainTrustSnapshot,
                mcpServers: mcpServers
            )
            refreshWalletFeatureState()
            refreshAFMTrainingFeatureState()
            return job
        } catch {
            job.marketplacePublishStatus = "publish-unavailable"
            job.adapterStatus = "\(job.adapterStatus) Marketplace publish failed: \(error.localizedDescription)"
            afmTrainingJobs[index] = job
            refreshAFMTrainingFeatureState()
            return job
        }
    }

    func callAFMPeerExpert(_ request: AFMA2ACallRequest) async -> AFMA2ACallResult {
        let experts = afmServiceSnapshot.peerExperts + afmTrainingJobs.map(\.peerExpert)
        guard let expert = experts.first(where: { $0.id == request.expertID }) else {
            let result = AFMA2ACallResult(
                request: request,
                expert: nil,
                status: .unavailable,
                summary: "AFMarket expert \(request.expertID) is not installed locally and was not reported by the registry.",
                transportSummary: "No A2A route available."
            )
            latestAFMA2ACallResult = result
            return result
        }

        guard request.userApproved else {
            let result = AFMA2ACallResult(
                request: request,
                expert: expert,
                status: .requiresApproval,
                summary: "A2A call to \(expert.displayName) requires explicit user approval before prompt or context is sent.",
                transportSummary: expert.availabilitySummary
            )
            latestAFMA2ACallResult = result
            return result
        }

        let status: AFMA2ACallResult.Status = expert.transport == .localEmbedded ? .localPreview : .prepared
        let summary: String
        switch expert.transport {
        case .localEmbedded:
            summary = "Prepared local embedded expert preview for \(expert.displayName) using its local adapter artifact. Foundation Model weight export is an external adapter boundary."
        case .registryIngest:
            summary = "Prepared A2A request envelope for \(expert.displayName). Production peer transport remains brokered by AFMarket routing."
        case .unavailable:
            summary = "\(expert.displayName) is registered, but no A2A ingest endpoint is available."
        }
        let result = AFMA2ACallResult(
            request: request,
            expert: expert,
            status: expert.transport == .unavailable ? .unavailable : status,
            summary: summary,
            transportSummary: expert.availabilitySummary
        )
        latestAFMA2ACallResult = result
        return result
    }

    func createEmbeddedWallet(label: String = "Embedded browser wallet") async -> WalletBridgeInfo {
        // Source the seed from secure Keychain storage, generating cryptographically-secure
        // entropy on first use instead of an in-memory UUID.
        let seed = walletSeedStore.loadOrCreateSeed(account: Self.embeddedWalletSeedAccount)
        let profile = retainedEmbeddedWalletProfile ?? EmbeddedWalletProfile(
            displayName: label,
            seedFingerprint: String(WalletPolicyEngine.sha256Hex(seed).prefix(16))
        )
        retainedEmbeddedWalletProfile = profile
        let activeChainRef = walletPortfolio.activeChainRef
        let networks = WalletNetwork.defaultNetworks(catalog: explorerCatalog)
        let accounts = WalletPolicyEngine.makeAccounts(seed: seed, networks: networks)
        walletPortfolio = WalletPortfolioSnapshot(
            isConnected: true,
            connectionKind: .nativeEmbedded,
            embeddedWallet: profile,
            activeChainRef: activeChainRef,
            networks: networks,
            accounts: accounts,
            recentReceipts: walletPortfolio.recentReceipts,
            controlPlane: .defaultDelegation(rootWalletFingerprint: profile.seedFingerprint),
            policySummary: "Native embedded wallet active. Apps and MCP servers receive only brokered wallet capabilities; signing and broadcast stay approval-gated.",
            productionSigningStatus: "Embedded wallet can create local policy receipts. Production chain signing and broadcast adapters are not configured."
        ).withChainTrust(chainTrustSnapshot)
        walletInfo = walletInfo(from: walletPortfolio)
        refreshWalletFeatureState()
        return walletInfo
    }

    func connectWallet() async -> WalletBridgeInfo {
        await createEmbeddedWallet(label: "Embedded browser wallet")
    }

    func disconnectWallet() async -> WalletBridgeInfo {
        walletPortfolio = WalletPortfolioSnapshot.disconnected.withChainTrust(chainTrustSnapshot)
        walletInfo = walletInfo(from: walletPortfolio)
        refreshWalletFeatureState()
        return walletInfo
    }

    func switchWalletNetwork(_ chainRef: String) async -> WalletBridgeInfo {
        let normalized = ChainTrustStatus.normalized(chainRef)
        guard walletPortfolio.network(forChainRef: normalized) != nil else {
            return walletInfo
        }
        walletPortfolio.activeChainRef = normalized
        walletInfo = walletInfo(from: walletPortfolio)
        refreshWalletFeatureState()
        return walletInfo
    }

    func evaluateSpend(_ request: WalletSpendRequest) async -> WalletSpendDecision {
        let preview = await previewWalletTransfer(
            WalletTransferRequest(
                chainRef: walletPortfolio.activeChainRef,
                amount: request.amount,
                asset: request.currency,
                destination: request.destination,
                reason: request.reason
            )
        )
        switch preview.status {
        case .ready:
            return WalletSpendDecision(
                status: .approved,
                reason: preview.reason
            )
        case .needsApproval:
            return WalletSpendDecision(status: .needsApproval, reason: preview.reason)
        case .rejected:
            return WalletSpendDecision(status: .rejected, reason: preview.reason)
        }
    }

    func previewWalletTransfer(_ request: WalletTransferRequest) async -> WalletTransferPreview {
        WalletPolicyEngine.preview(
            request: request,
            portfolio: walletPortfolio,
            chainTrust: chainTrustSnapshot
        )
    }

    func signWalletTransfer(_ request: WalletTransferRequest) async -> WalletTransferReceipt {
        let preview = await previewWalletTransfer(request)
        let receipt = WalletPolicyEngine.receipt(request: request, preview: preview)
        walletPortfolio.recentReceipts.insert(receipt, at: 0)
        if walletPortfolio.recentReceipts.count > 50 {
            walletPortfolio.recentReceipts.removeLast(walletPortfolio.recentReceipts.count - 50)
        }
        walletInfo = walletInfo(from: walletPortfolio)
        return receipt
    }

    func blockchainHostContract(
        for principal: LocalCapabilityPrincipal,
        grant: BlockchainCapabilityGrant
    ) -> BlockchainHostContract {
        BlockchainHostContract(
            principal: principal,
            grant: grant,
            chainTrust: chainTrustSnapshot,
            walletPortfolio: walletPortfolio
        )
    }

    func prepareWalletTransaction(
        _ request: WalletTransferRequest,
        principal: LocalCapabilityPrincipal,
        grant: BlockchainCapabilityGrant
    ) async -> WalletPreparedTransaction {
        let chainRef = request.chainRef ?? walletPortfolio.activeChainRef
        if let denial = grant.denialReason(
            for: .prepareTransactions,
            chainRef: chainRef,
            amount: request.amount
        ) {
            let preview = WalletPolicyEngine.preview(
                request: request,
                portfolio: walletPortfolio,
                chainTrust: chainTrustSnapshot
            )
            return WalletPreparedTransaction(
                principal: principal,
                request: request,
                preview: preview,
                status: .rejected,
                message: denial
            )
        }

        let preview = await previewWalletTransfer(request)
        let status: WalletPreparedTransaction.Status
        switch preview.status {
        case .ready: status = .ready
        case .needsApproval: status = .needsApproval
        case .rejected: status = .rejected
        }
        return WalletPreparedTransaction(
            principal: principal,
            request: request,
            preview: preview,
            status: status,
            message: preview.reason
        )
    }

    func simulateWalletTransaction(_ prepared: WalletPreparedTransaction) async -> WalletTransactionSimulation {
        let status: WalletTransactionSimulation.Status
        switch prepared.status {
        case .ready: status = .success
        case .needsApproval: status = .needsApproval
        case .rejected: status = .rejected
        }
        return WalletTransactionSimulation(
            id: UUID(),
            preparedTransactionID: prepared.id,
            status: status,
            message: prepared.preview.status == .ready
                ? "Simulation contract accepted the prepared transaction. Production simulation adapter is not configured."
                : prepared.message,
            feeEstimate: prepared.preview.feeEstimate,
            chainTrustSummary: prepared.preview.chainTrustSummary
        )
    }

    func requestWalletSignature(
        _ prepared: WalletPreparedTransaction,
        grant: BlockchainCapabilityGrant
    ) async -> WalletTransferReceipt {
        let chainRef = prepared.request.chainRef ?? walletPortfolio.activeChainRef
        if let denial = grant.denialReason(
            for: .requestSigning,
            chainRef: chainRef,
            amount: prepared.request.amount
        ) {
            return deniedReceipt(
                request: prepared.request,
                preview: prepared.preview,
                message: denial
            )
        }
        return await signWalletTransfer(prepared.request)
    }

    func requestWalletBroadcast(
        _ receipt: WalletTransferReceipt,
        principal: LocalCapabilityPrincipal,
        grant: BlockchainCapabilityGrant
    ) async -> WalletBroadcastResult {
        if let denial = grant.denialReason(
            for: .requestBroadcast,
            chainRef: receipt.chainRef,
            amount: Decimal(string: receipt.amountText)
        ) {
            return WalletBroadcastResult(
                id: UUID(),
                principal: principal,
                receiptID: receipt.id,
                chainRef: receipt.chainRef,
                status: .denied,
                transactionHash: nil,
                explorerURL: receipt.explorerURL,
                message: denial
            )
        }

        guard receipt.status == .policySigned else {
            return WalletBroadcastResult(
                id: UUID(),
                principal: principal,
                receiptID: receipt.id,
                chainRef: receipt.chainRef,
                status: .needsApproval,
                transactionHash: nil,
                explorerURL: receipt.explorerURL,
                message: "Only policy-signed receipts can request broadcast."
            )
        }

        guard receipt.broadcastMode != .unavailable else {
            return WalletBroadcastResult(
                id: UUID(),
                principal: principal,
                receiptID: receipt.id,
                chainRef: receipt.chainRef,
                status: .unavailable,
                transactionHash: nil,
                explorerURL: receipt.explorerURL,
                message: "Broadcast adapter for \(receipt.chainRef) is unavailable; no transaction was submitted."
            )
        }

        return WalletBroadcastResult(
            id: UUID(),
            principal: principal,
            receiptID: receipt.id,
            chainRef: receipt.chainRef,
            status: .unavailable,
            transactionHash: nil,
            explorerURL: receipt.explorerURL,
            message: "Broadcast contract is defined, but production broadcast submission is not enabled."
        )
    }

    func explorerURL(for target: BlockchainExplorerTarget) -> URL? {
        explorerCatalog.url(for: target)
    }

    func updateMCPServer(_ server: MCPServerConfiguration) async -> [MCPServerConfiguration] {
        let sanitized = server.sanitizedForSave
        guard let index = mcpServers.firstIndex(where: { $0.id == sanitized.id }) else {
            mcpServers.append(sanitized)
            refreshMCPFeatureState()
            return mcpServers
        }
        mcpServers[index] = sanitized
        refreshMCPFeatureState()
        return mcpServers
    }

    func addMCPServer(transport: MCPServerTransport) async -> MCPServerConfiguration {
        let server = MCPServerConfiguration.newServer(transport: transport)
        mcpServers.append(server)
        refreshMCPFeatureState()
        return server
    }

    func removeMCPServer(_ id: String) async -> [MCPServerConfiguration] {
        mcpServers.removeAll { $0.id == id }
        refreshMCPFeatureState()
        return mcpServers
    }

    func connectMCPServer(_ id: String) async -> MCPServerConfiguration? {
        guard let index = mcpServers.firstIndex(where: { $0.id == id }) else { return nil }
        var server = mcpServers[index].sanitizedForSave
        if let validationError = server.validationError() {
            server.status = MCPServerConfiguration.failedStatus(validationError)
        } else {
            server.status = server.configuredPreviewStatus(now: Date())
        }
        mcpServers[index] = server
        refreshMCPFeatureState()
        return server
    }

    func disconnectMCPServer(_ id: String) async -> MCPServerConfiguration? {
        guard let index = mcpServers.firstIndex(where: { $0.id == id }) else { return nil }
        var server = mcpServers[index]
        server.status = server.enabled ? MCPServerConfiguration.disconnectedStatus() : .disabled
        mcpServers[index] = server
        refreshMCPFeatureState()
        return server
    }

    @discardableResult
    func startDownload(_ url: URL, autoStart: Bool = true) async -> DownloadBridgeItem {
        let item = DownloadBridgeItem(
            urlString: url.absoluteString,
            fileName: Self.fileName(for: url),
            state: autoStart ? .downloading : .queued,
            progress: autoStart ? 0.05 : 0
        )
        downloadItems.insert(item, at: 0)

        guard autoStart else {
            return item
        }

        let task = Task { [weak self] in
            do {
                let (temporaryURL, response) = try await URLSession.shared.download(from: url)
                guard !Task.isCancelled else {
                    self?.markDownloadCancelled(item.id)
                    return
                }

                let fileName = response.suggestedFilename ?? Self.fileName(for: url)
                let destination = FileManager.default.temporaryDirectory.appendingPathComponent(fileName)
                try? FileManager.default.removeItem(at: destination)
                try FileManager.default.moveItem(at: temporaryURL, to: destination)
                self?.completeDownload(item.id, localURL: destination, fileName: fileName)
            } catch is CancellationError {
                self?.markDownloadCancelled(item.id)
            } catch {
                self?.failDownload(item.id, message: error.localizedDescription)
            }
        }
        downloadTasks[item.id] = task
        return item
    }

    @discardableResult
    func cancelDownload(_ id: UUID) async -> DownloadBridgeItem? {
        downloadTasks[id]?.cancel()
        downloadTasks[id] = nil
        return markDownloadCancelled(id)
    }

    private static func makeFeatureStates(
        configuration: RuntimeBridgeConfiguration,
        privateOverlayRuntimeSnapshot: PrivateOverlayRuntimeSnapshot,
        privateOverlayManagedRuntimeSnapshot: PrivateOverlayManagedRuntimeSnapshot,
        afmSnapshot: AFMServiceSnapshot,
        llmRouterSnapshot: LLMRouterServiceSnapshot,
        llmGatewaySnapshot: LLMGatewayServiceSnapshot,
        chainTrustSnapshot: ChainTrustRegistry,
        mcpServers: [MCPServerConfiguration]
    ) -> [RuntimeFeatureState] {
        let copilotStatus: String
        let copilotMode: RuntimeBridgeMode
        if llmRouterSnapshot.isModelAvailable(provider: .appleFoundation) {
            copilotStatus = "LLM router + local-first provider"
            copilotMode = .service
        } else if llmGatewaySnapshot.isModelAvailable {
            copilotStatus = "LLM Gateway encrypted privacy path"
            copilotMode = .remote
        } else if afmSnapshot.coreCopilotServicesAvailable {
            copilotStatus = "AFM router + pipelines"
            copilotMode = .service
        } else {
            copilotStatus = "Local fallback bridge"
            copilotMode = .local
        }
        let chainTrustMode: RuntimeBridgeMode = {
            switch chainTrustSnapshot.strongestState {
            case .verified:
                return .local
            case .proofChecked, .syncing, .stale:
                return .service
            case .rpcFallback:
                return .gateway
            case .failed, .unavailable:
                return .unavailable
            }
        }()
        let chainTrustAvailable = chainTrustSnapshot.strongestState != .unavailable
            && chainTrustSnapshot.strongestState != .failed
        let mcpInventory = MCPServerInventory(servers: mcpServers)
        let mcpMode: RuntimeBridgeMode = mcpInventory.connectedCount > 0 ? .service : .local
        let privateOverlayMode: RuntimeBridgeMode = privateOverlayRuntimeSnapshot.hasOperationalRuntime ? .local : .unavailable
        let privateOverlayStatus = privateOverlayManagedRuntimeSnapshot.statuses.isEmpty
            ? privateOverlayRuntimeSnapshot.summary
            : "\(privateOverlayRuntimeSnapshot.summary); \(privateOverlayManagedRuntimeSnapshot.summary)"

        return [
            RuntimeFeatureState(feature: .webBrowsing, mode: .native, isAvailable: true, status: "WKWebView"),
            RuntimeFeatureState(feature: .tabs, mode: .native, isAvailable: true, status: "Swift state"),
            RuntimeFeatureState(
                feature: .decentralizedProtocols,
                mode: configuration.nativeStorageAdapters.enabledNetworkIDs.isEmpty
                    ? (configuration.remoteRuntimeBaseURL == nil ? .gateway : .remote)
                    : .native,
                isAvailable: true,
                status: configuration.nativeStorageAdapters.enabledNetworkIDs.isEmpty
                    ? (configuration.remoteRuntimeBaseURL == nil ? "Content gateway and resolver contract" : "Remote content resolver bridge")
                    : "Native/local storage adapters"
            ),
            RuntimeFeatureState(
                feature: .privateOverlayProtocols,
                mode: privateOverlayMode,
                isAvailable: privateOverlayRuntimeSnapshot.hasOperationalRuntime,
                status: privateOverlayStatus
            ),
            RuntimeFeatureState(
                feature: .vpnClient,
                mode: configuration.vpnClient.isRuntimeAvailable ? .native : .unavailable,
                isAvailable: configuration.vpnClient.isRuntimeAvailable,
                status: configuration.vpnClient.statusText
            ),
            RuntimeFeatureState(
                feature: .architectureOverview,
                mode: .gateway,
                isAvailable: true,
                status: "Light clients + AF Market + ZeroK + LLM Gateway"
            ),
            RuntimeFeatureState(
                feature: .chainTrust,
                mode: chainTrustMode,
                isAvailable: chainTrustAvailable,
                status: "\(chainTrustSnapshot.runtimeStatusText); \(ActiveChainSemanticSandbox.runtimeSummary); \(ActiveChainSemanticSandbox.verifierStatus)"
            ),
            RuntimeFeatureState(
                feature: .mcpServers,
                mode: mcpMode,
                isAvailable: true,
                status: mcpInventory.summary
            ),
            RuntimeFeatureState(
                feature: .a2uiRendering,
                mode: .native,
                isAvailable: true,
                status: "A2UISwiftUI renderer"
            ),
            RuntimeFeatureState(
                feature: .logosRuntime,
                mode: .local,
                isAvailable: true,
                status: "Logos Basecamp profile ready"
            ),
            RuntimeFeatureState(
                feature: .aztecProtocol,
                mode: .local,
                isAvailable: true,
                status: "Aztec PXE protocol profile ready"
            ),
            RuntimeFeatureState(
                feature: .afmServices,
                mode: afmSnapshot.allServicesAvailable ? .service : .unavailable,
                isAvailable: afmSnapshot.allServicesAvailable,
                status: afmSnapshot.serviceStatusText
            ),
            RuntimeFeatureState(
                feature: .copilot,
                mode: copilotMode,
                isAvailable: true,
                status: copilotStatus
            ),
            RuntimeFeatureState(feature: .wallet, mode: .local, isAvailable: true, status: "Local policy bridge"),
            RuntimeFeatureState(feature: .downloads, mode: .native, isAvailable: true, status: "URLSession bridge")
        ]
    }

    private func recordChainTrustEvidence(from report: AFMNodeVerificationReport) -> ChainTrustStatus? {
        let update = chainTrustSnapshot.recordAFMarketVerification(report)
        featureStates = Self.makeFeatureStates(
            configuration: configuration,
            privateOverlayRuntimeSnapshot: privateOverlayRuntimeSnapshot,
            privateOverlayManagedRuntimeSnapshot: privateOverlayManagedRuntimeSnapshot,
            afmSnapshot: afmServiceSnapshot,
            llmRouterSnapshot: llmRouterServiceSnapshot,
            llmGatewaySnapshot: llmGatewayServiceSnapshot,
            chainTrustSnapshot: chainTrustSnapshot,
            mcpServers: mcpServers
        )
        refreshWalletFeatureState()
        return update
    }

    private func decentralizedResolution(
        namespace: String,
        url: URL,
        originalInput: String
    ) -> RuntimeBridgeResolution {
        guard let resolvedURL = decentralizedGatewayURL(namespace: namespace, url: url) else {
            return RuntimeBridgeResolution(
                originalInput: originalInput,
                resolvedURLString: nil,
                source: .unsupported,
                message: "The \(namespace.uppercased()) address is missing a content identifier."
            )
        }

        return RuntimeBridgeResolution(
            originalInput: originalInput,
            resolvedURLString: resolvedURL.absoluteString,
            source: namespace == "ipfs" ? .ipfsGateway : .ipnsGateway,
            message: "Resolved \(namespace.uppercased()) through the iOS gateway bridge."
        )
    }

    private func privateOverlayResolution(
        network: PrivateOverlayNetwork,
        originalInput: String
    ) -> RuntimeBridgeResolution {
        let canonicalInput = network.canonicalURI(for: originalInput)
        guard let endpoint = configuration.privateOverlayAdapters.endpoint(for: network.id) else {
            return RuntimeBridgeResolution(
                originalInput: canonicalInput,
                resolvedURLString: nil,
                source: .privateOverlayAdapterRequired,
                message: "\(network.title) requires the local \(network.id) private-overlay adapter. dBrowser will not search, resolve DNS, or use clearnet fallback for this address.",
                isContentLoadable: false
            )
        }
        if let runtimeStatus = privateOverlayRuntimeSnapshot.status(for: network),
           runtimeStatus.blocksNavigation {
            return RuntimeBridgeResolution(
                originalInput: canonicalInput,
                resolvedURLString: nil,
                source: .privateOverlayAdapterRequired,
                message: "\(network.title) local runtime is \(runtimeStatus.readiness.statusText): \(runtimeStatus.message) dBrowser will not search, resolve DNS, or use clearnet fallback for this address.",
                isContentLoadable: false
            )
        }
        guard let adapterURL = network.localAdapterURL(for: canonicalInput, endpoint: endpoint) else {
            return RuntimeBridgeResolution(
                originalInput: canonicalInput,
                resolvedURLString: nil,
                source: .privateOverlayAdapterRequired,
                message: "\(endpoint.displayName) could not build a local adapter URL for this private-overlay address.",
                isContentLoadable: false
            )
        }

        return RuntimeBridgeResolution(
            originalInput: canonicalInput,
            resolvedURLString: adapterURL.absoluteString,
            source: .privateOverlayLocalAdapter,
            message: "Routing \(network.title) through \(endpoint.displayName). dBrowser will not record this tab in history or smart history."
        )
    }

    private func decentralizedStorageResolution(
        profile: DecentralizedStorageNetwork,
        url: URL,
        originalInput: String
    ) -> RuntimeBridgeResolution {
        let contentResolution = profile.contentResolution(
            for: originalInput,
            url: url,
            nativeAdapters: configuration.nativeStorageAdapters,
            remoteRuntimeBaseURL: configuration.remoteRuntimeBaseURL,
            decentralizedGatewayHost: configuration.decentralizedGatewayHost,
            walrusAggregatorBaseURL: configuration.walrusAggregatorBaseURL
        )

        switch contentResolution.state {
        case .loadableGateway:
            return RuntimeBridgeResolution(
                originalInput: originalInput,
                resolvedURLString: contentResolution.url?.absoluteString,
                source: .decentralizedStorageGateway,
                message: contentResolution.message,
                isContentLoadable: contentResolution.isLoadable,
                contentAccess: contentResolution.state
            )
        case .remoteRuntime:
            return RuntimeBridgeResolution(
                originalInput: originalInput,
                resolvedURLString: contentResolution.url?.absoluteString,
                source: .remoteRuntime,
                message: contentResolution.message,
                isContentLoadable: contentResolution.isLoadable,
                contentAccess: contentResolution.state
            )
        case .nativeAdapter:
            return RuntimeBridgeResolution(
                originalInput: originalInput,
                resolvedURLString: contentResolution.url?.absoluteString,
                source: .decentralizedStorageNativeAdapter,
                message: contentResolution.message,
                isContentLoadable: contentResolution.isLoadable,
                contentAccess: contentResolution.state
            )
        case .localResolverRequired, .unsupportedLocator:
            return RuntimeBridgeResolution(
                originalInput: originalInput,
                resolvedURLString: nil,
                source: .decentralizedStorageResolverRequired,
                message: contentResolution.message,
                isContentLoadable: false,
                contentAccess: contentResolution.state
            )
        }
    }

    private func ensResolution(url: URL, originalInput: String) -> RuntimeBridgeResolution {
        let rawName = url.host?.isEmpty == false ? url.host! : url.path.trimmingCharacters(in: CharacterSet(charactersIn: "/"))
        guard let resolvedURL = ensGatewayURL(name: rawName, path: url.host == nil ? "" : url.path, query: url.query, fragment: url.fragment) else {
            return RuntimeBridgeResolution(
                originalInput: originalInput,
                resolvedURLString: nil,
                source: .unsupported,
                message: "The ENS address is missing a name."
            )
        }

        return RuntimeBridgeResolution(
            originalInput: originalInput,
            resolvedURLString: resolvedURL.absoluteString,
            source: .ensGateway,
            message: "Resolved ENS through the iOS gateway bridge."
        )
    }

    private func decentralizedGatewayURL(namespace: String, url: URL) -> URL? {
        var root = url.host ?? ""
        var path = url.path

        if root.isEmpty {
            let trimmedPath = url.path.trimmingCharacters(in: CharacterSet(charactersIn: "/"))
            let parts = trimmedPath.split(separator: "/", maxSplits: 1).map(String.init)
            root = parts.first ?? ""
            path = parts.count > 1 ? "/\(parts[1])" : ""
        }

        guard !root.isEmpty else {
            return nil
        }

        var components = URLComponents()
        components.scheme = "https"
        components.host = configuration.decentralizedGatewayHost
        components.path = "/\(namespace)/\(root)\(path)"
        components.query = url.query
        components.fragment = url.fragment
        return components.url
    }

    private func ensGatewayURL(name: String, path: String = "", query: String? = nil, fragment: String? = nil) -> URL? {
        let trimmedName = name.trimmingCharacters(in: CharacterSet(charactersIn: "/").union(.whitespacesAndNewlines))
        guard Self.isDecentralizedName(trimmedName) else {
            return nil
        }

        var components = URLComponents()
        components.scheme = "https"
        components.host = "\(trimmedName).\(configuration.ensGatewaySuffix)"
        components.path = path
        components.query = query
        components.fragment = fragment
        return components.url
    }

    private func completeDownload(_ id: UUID, localURL: URL, fileName: String) {
        guard let index = downloadItems.firstIndex(where: { $0.id == id }) else { return }
        downloadItems[index].fileName = fileName
        downloadItems[index].state = .completed
        downloadItems[index].progress = 1
        downloadItems[index].localURL = localURL
        downloadItems[index].errorMessage = nil
        downloadTasks[id] = nil
    }

    private func failDownload(_ id: UUID, message: String) {
        guard let index = downloadItems.firstIndex(where: { $0.id == id }) else { return }
        downloadItems[index].state = .failed
        downloadItems[index].errorMessage = message
        downloadTasks[id] = nil
    }

    @discardableResult
    private func markDownloadCancelled(_ id: UUID) -> DownloadBridgeItem? {
        guard let index = downloadItems.firstIndex(where: { $0.id == id }) else { return nil }
        downloadItems[index].state = .cancelled
        downloadItems[index].progress = 0
        downloadTasks[id] = nil
        return downloadItems[index]
    }

    private func walletInfo(from portfolio: WalletPortfolioSnapshot) -> WalletBridgeInfo {
        let account = portfolio.activeAccount
        let network = portfolio.activeNetwork
        return WalletBridgeInfo(
            isConnected: portfolio.isConnected,
            address: account?.address,
            network: network?.displayName ?? "iOS local policy",
            policy: portfolio.policySummary,
            activeChainRef: portfolio.activeChainRef,
            explorerURLString: account?.explorerURL(in: explorerCatalog)?.absoluteString,
            productionSigningStatus: portfolio.productionSigningStatus
        )
    }

    private func deniedReceipt(
        request: WalletTransferRequest,
        preview: WalletTransferPreview,
        message: String
    ) -> WalletTransferReceipt {
        let chainRef = preview.network?.chainRef ?? request.chainRef ?? walletPortfolio.activeChainRef
        let account = preview.account ?? walletPortfolio.account(forChainRef: chainRef)
        let asset = request.asset?.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty == false
            ? request.asset!
            : preview.network?.nativeAsset ?? walletPortfolio.network(forChainRef: chainRef)?.nativeAsset ?? "asset"
        return WalletTransferReceipt(
            id: UUID(),
            request: request,
            chainRef: chainRef,
            fromAddress: account?.address ?? "",
            destination: request.destination,
            amountText: NSDecimalNumber(decimal: request.amount).stringValue,
            asset: asset,
            status: .rejected,
            signatureDigest: nil,
            transactionHash: nil,
            explorerURL: preview.explorerURL,
            broadcastMode: preview.broadcastMode,
            chainTrustSummary: preview.chainTrustSummary,
            message: message,
            createdAt: Date()
        )
    }

    private func refreshWalletFeatureState() {
        guard let index = featureStates.firstIndex(where: { $0.feature == .wallet }) else { return }
        let controlPlaneSummary = walletPortfolio.controlPlane.policySummary
        featureStates[index].status = walletPortfolio.isConnected
            ? "\(walletPortfolio.connectionKind.title): \(walletPortfolio.activeNetwork?.displayName ?? "Wallet"), \(controlPlaneSummary)"
            : "Embedded wallet available, \(controlPlaneSummary)"
        featureStates[index].mode = .local
        featureStates[index].isAvailable = true
    }

    private func refreshAFMTrainingFeatureState() {
        guard let index = featureStates.firstIndex(where: { $0.feature == .afmServices }) else { return }
        let localExpertCount = afmTrainingJobs.count
        guard localExpertCount > 0 else { return }
        let publishedCount = afmTrainingJobs.filter(\.isPublishedToMarketplace).count
        let baseStatus = featureStates[index].status
            .components(separatedBy: ", local expert training:")
            .first ?? featureStates[index].status
        var suffix = "local expert training: \(localExpertCount) job\(localExpertCount == 1 ? "" : "s")"
        if publishedCount > 0 {
            suffix += ", \(publishedCount) published"
        }
        featureStates[index].status = "\(baseStatus), \(suffix)"
        featureStates[index].mode = afmServiceSnapshot.allServicesAvailable ? .service : .local
        featureStates[index].isAvailable = true
    }

    private func refreshMCPFeatureState() {
        guard let index = featureStates.firstIndex(where: { $0.feature == .mcpServers }) else { return }
        let inventory = MCPServerInventory(servers: mcpServers)
        featureStates[index].status = inventory.summary
        featureStates[index].mode = inventory.connectedCount > 0 ? .service : .local
        featureStates[index].isAvailable = true
    }

    private static func isDecentralizedName(_ input: String) -> Bool {
        let lowercased = input.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        guard !lowercased.isEmpty, !lowercased.contains(" ") else {
            return false
        }

        return [".eth", ".crypto", ".blockchain"].contains { lowercased.hasSuffix($0) }
    }

    private static func fileName(for url: URL) -> String {
        let lastPathComponent = url.lastPathComponent.trimmingCharacters(in: .whitespacesAndNewlines)
        return lastPathComponent.isEmpty ? "download" : lastPathComponent
    }

}
