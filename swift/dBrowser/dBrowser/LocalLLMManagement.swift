import Foundation

#if os(macOS)
import ControlPlane
import Contracts
#endif

enum LocalLLMControlPlaneMode: String, Equatable, CaseIterable {
    case disconnected
    case connected
    case embedded
    case unavailable

    var title: String {
        switch self {
        case .disconnected:
            return "Disconnected"
        case .connected:
            return "Connected"
        case .embedded:
            return "Embedded"
        case .unavailable:
            return "Unavailable"
        }
    }
}

struct LocalLLMRecommendedImport: Equatable {
    enum SourceKind: String, Equatable {
        case local
        case huggingFace

        var title: String {
            switch self {
            case .local:
                return "Local folder"
            case .huggingFace:
                return "Hugging Face"
            }
        }
    }

    var displayName: String
    var sourceKind: SourceKind
    var sourceRef: String
    var packageSummary: String
    var readinessSummary: String

    var managementBoundarySummary: String {
        "Importing registers this model with SwiftLM for inspection and runtime management. It does not connect a Copilot inference executor or make the model selectable by itself."
    }

    static func current(fileManager: FileManager = .default) -> LocalLLMRecommendedImport {
        let selection = BundledLLMSelection.recommended
        let profile = selection.profile

        if let localURL = selection.localWorkspaceModelURL(fileManager: fileManager) {
            return LocalLLMRecommendedImport(
                displayName: profile.displayName,
                sourceKind: .local,
                sourceRef: localURL.path,
                packageSummary: profile.swiftPackageSummary,
                readinessSummary: profile.readinessSummary
            )
        }

        return LocalLLMRecommendedImport(
            displayName: profile.displayName,
            sourceKind: .huggingFace,
            sourceRef: profile.huggingFaceID,
            packageSummary: profile.swiftPackageSummary,
            readinessSummary: profile.readinessSummary
        )
    }
}

struct LocalLLMCopilotReadiness: Equatable {
    var isRunnable: Bool
    var reason: String

    init(profile: LLMModelProfile?) {
        guard let profile else {
            self.isRunnable = false
            self.reason = "The local Copilot model profile is not registered."
            return
        }
        self.isRunnable = profile.availability.isRunnable
        self.reason = profile.availability.message
    }
}

struct LocalLLMHardwareSummary: Equatable {
    var chipFamily: String
    var unifiedMemory: String
    var freeDisk: String
    var gpuCores: String
    var osVersion: String

    var isAvailable: Bool {
        self != .empty
    }

    static let empty = LocalLLMHardwareSummary(
        chipFamily: "Unknown",
        unifiedMemory: "Unknown",
        freeDisk: "Unknown",
        gpuCores: "Unknown",
        osVersion: "Unknown"
    )
}

struct LocalLLMBackendSummary: Identifiable, Equatable {
    var id: String
    var kind: String
    var status: String
    var version: String
    var runtimePath: String
    var capabilities: [String]

    var canInstall: Bool {
        status == "missing" || status == "unhealthy"
    }
}

struct LocalLLMModelSummary: Identifiable, Equatable {
    var id: String
    var displayName: String
    var source: String
    var family: String
    var architecture: String
    var quantization: String
    var status: String
    var sizeOnDisk: String
    var contextWindow: String
    var capabilities: [String]
    var warnings: [String]

    var validatedForNativeChat = false

    var canInspect: Bool {
        status != "inspecting"
    }

    var canValidate: Bool {
        status != "validating"
    }

    var canWarm: Bool {
        status == "ready" || status == "warmable" || status == "downloaded" || status == "discovered"
    }
}

struct LocalLLMEngineSummary: Identifiable, Equatable {
    var id: String
    var modelID: String
    var backendID: String
    var queueDepth: String
    var outputTokensPerSecond: String
    var peakMemory: String
    var isWarm: Bool
}

struct LocalLLMManagementState: Equatable {
    var mode: LocalLLMControlPlaneMode
    var statusLine: String
    var baseURL: String
    var health: String
    var developerKeyPreview: String?
    var hardware: LocalLLMHardwareSummary
    var backends: [LocalLLMBackendSummary]
    var models: [LocalLLMModelSummary]
    var activeEngines: [LocalLLMEngineSummary]
    var recommendedImport: LocalLLMRecommendedImport
    var lastError: String?
    var isWorking: Bool

    var importedModelCountText: String {
        "\(models.count) model\(models.count == 1 ? "" : "s")"
    }

    var activeEngineCountText: String {
        "\(activeEngines.count) engine\(activeEngines.count == 1 ? "" : "s")"
    }

    static func disconnected(
        message: String = "SwiftLM control plane is not connected.",
        baseURL: String = LocalLLMManager.defaultBaseURLString,
        error: String? = nil
    ) -> LocalLLMManagementState {
        LocalLLMManagementState(
            mode: .disconnected,
            statusLine: message,
            baseURL: baseURL,
            health: "offline",
            developerKeyPreview: nil,
            hardware: .empty,
            backends: [],
            models: [],
            activeEngines: [],
            recommendedImport: .current(),
            lastError: error,
            isWorking: false
        )
    }

    static func unavailable(_ message: String) -> LocalLLMManagementState {
        LocalLLMManagementState(
            mode: .unavailable,
            statusLine: message,
            baseURL: LocalLLMManager.defaultBaseURLString,
            health: "unavailable",
            developerKeyPreview: nil,
            hardware: .empty,
            backends: [],
            models: [],
            activeEngines: [],
            recommendedImport: .current(),
            lastError: message,
            isWorking: false
        )
    }
}

struct LocalChatTarget: Equatable {
    let modelID: String
    let instanceID: String
}

extension LocalLLMManagementState {
    var recommendedSource: String {
        let kind = recommendedImport.sourceKind == .local ? "local" : "hf"
        return "\(kind): \(recommendedImport.sourceRef)"
    }

    var chatTarget: LocalChatTarget? {
        guard mode == .embedded, health == "ok", lastError == nil, !isWorking else { return nil }
        let matches = models.filter { $0.source == recommendedSource }
        guard matches.count == 1, let model = matches.first, model.status == "ready",
              model.validatedForNativeChat, model.capabilities.contains("Chat") else { return nil }
        let engines = activeEngines.filter { $0.modelID == model.id }
        guard engines.count == 1, let engine = engines.first, engine.isWarm,
              engine.backendID == "mlx-native" else { return nil }
        return LocalChatTarget(modelID: model.id, instanceID: engine.id)
    }
}

@MainActor
protocol LocalChatExecuting: AnyObject {
    var currentState: LocalLLMManagementState { get }
    func completeLocalChat(_ prompt: String, target: LocalChatTarget) async throws -> String
}

@MainActor
protocol LocalLLMManaging: AnyObject {
    var currentState: LocalLLMManagementState { get }
    func refresh() async -> LocalLLMManagementState
    func connect() async -> LocalLLMManagementState
    func bootstrapEmbeddedControlPlane() async -> LocalLLMManagementState
    func importRecommendedModel() async -> LocalLLMManagementState
    func inspectModel(id: String) async -> LocalLLMManagementState
    func validateModel(id: String) async -> LocalLLMManagementState
    func warmModel(id: String) async -> LocalLLMManagementState
    func stopEngine(id: String) async -> LocalLLMManagementState
    func installBackend(id: String) async -> LocalLLMManagementState
}

@MainActor
final class LocalLLMManager: LocalLLMManaging, LocalChatExecuting {
    nonisolated static let defaultBaseURLString = "http://127.0.0.1:8400"

    private(set) var currentState: LocalLLMManagementState

#if os(macOS)
    private var host: ControlPlaneHost?
    private var client: ControlPlaneClient
#endif

    init() {
        self.currentState = .disconnected()
#if os(macOS)
        self.client = ControlPlaneClient()
#endif
    }

    func completeLocalChat(_ prompt: String, target: LocalChatTarget) async throws -> String {
#if os(macOS)
        guard let host, let key = host.secrets.plaintextKey, currentState.chatTarget == target else {
            throw URLError(.notConnectedToInternet)
        }
        return try await host.service.completeLocalChat(modelID: target.modelID, instanceID: target.instanceID,
                                                        prompt: prompt, developerKey: key)
#else
        throw URLError(.unsupportedURL)
#endif
    }

    func refresh() async -> LocalLLMManagementState {
#if os(macOS)
        guard host != nil else { return setState(.disconnected(message: "Start Embedded to manage SwiftLM.")) }
        return await loadOverview(mode: .embedded, successStatus: "Managing embedded SwiftLM.")
#else
        return setState(.unavailable("SwiftLM control-plane management is currently available on macOS."))
#endif
    }

    func connect() async -> LocalLLMManagementState {
        await bootstrapEmbeddedControlPlane()
    }

    func bootstrapEmbeddedControlPlane() async -> LocalLLMManagementState {
#if os(macOS)
        if let host {
            let refreshedState = await refresh()
            if refreshedState.mode == .embedded {
                return refreshedState
            }
            await host.stop()
            self.host = nil
            self.client = ControlPlaneClient()
        }

        do {
            let candidateHost = try await ControlPlaneHost.bootstrap()
            do {
                try await candidateHost.start()
                self.host = candidateHost
                self.client = ControlPlaneClient(host: candidateHost)
                let state = await loadOverview(
                    mode: .embedded,
                    successStatus: "Embedded SwiftLM control plane is running at \(Self.defaultBaseURLString)."
                )
                if state.mode == .disconnected {
                    await candidateHost.stop()
                    self.host = nil
                    self.client = ControlPlaneClient()
                }
                return state
            } catch {
                await candidateHost.stop()
                throw error
            }
        } catch {
            return setState(.disconnected(
                message: "Failed to start SwiftLM control plane.",
                error: describe(error)
            ))
        }
#else
        return setState(.unavailable("SwiftLM embedded control-plane bootstrap is currently available on macOS."))
#endif
    }

    func importRecommendedModel() async -> LocalLLMManagementState {
#if os(macOS)
        let recommended = LocalLLMRecommendedImport.current()
        do {
            let sourceKind: Contracts.SourceKind = recommended.sourceKind == .local ? .local : .huggingFace
            let record = try await client.importModel(
                ImportModelRequest(
                    displayName: recommended.displayName,
                    sourceKind: sourceKind,
                    sourceRef: recommended.sourceRef
                )
            )
            return await loadOverview(
                mode: host == nil ? .connected : .embedded,
                successStatus: "Imported \(record.ref.displayName) into SwiftLM."
            )
        } catch {
            return setState(failedState(prefix: "Import failed", error: error))
        }
#else
        return setState(.unavailable("SwiftLM model import is currently available on macOS."))
#endif
    }

    func inspectModel(id: String) async -> LocalLLMManagementState {
#if os(macOS)
        do {
            let record = try await client.inspectModel(id: id)
            return await loadOverview(
                mode: host == nil ? .connected : .embedded,
                successStatus: "Inspected \(record.ref.displayName)."
            )
        } catch {
            return setState(failedState(prefix: "Inspect failed", error: error))
        }
#else
        return setState(.unavailable("SwiftLM model inspection is currently available on macOS."))
#endif
    }

    private func preferredBackend(for id: String) -> String? {
        currentState.models.contains { $0.id == id && $0.source == currentState.recommendedSource }
            ? "mlx-native" : nil
    }

    func validateModel(id: String) async -> LocalLLMManagementState {
#if os(macOS)
        do {
            guard let host else { throw URLError(.userAuthenticationRequired) }
            let report = try await host.service.validateModel(id: id, preferredBackendId: preferredBackend(for: id))
            return await loadOverview(
                mode: .embedded,
                successStatus: "Validated \(id) on \(report.backendId) with \(report.riskTier.rawValue) risk."
            )
        } catch {
            return setState(failedState(prefix: "Validation failed", error: error))
        }
#else
        return setState(.unavailable("SwiftLM model validation is currently available on macOS."))
#endif
    }

    func warmModel(id: String) async -> LocalLLMManagementState {
#if os(macOS)
        do {
            let instance = try await client.launch(
                LaunchSpec(modelId: id, preferredBackendId: preferredBackend(for: id),
                           requestMode: .chat, maxContext: 8_192, maxOutputTokens: 512, enableTools: false)
            )
            return await loadOverview(
                mode: host == nil ? .connected : .embedded,
                successStatus: "Launched \(id) on \(instance.backendId)."
            )
        } catch {
            return setState(failedState(prefix: "Launch failed", error: error))
        }
#else
        return setState(.unavailable("SwiftLM model launch is currently available on macOS."))
#endif
    }

    func stopEngine(id: String) async -> LocalLLMManagementState {
#if os(macOS)
        do {
            let instance = try await client.stopEngine(id: id)
            return await loadOverview(
                mode: host == nil ? .connected : .embedded,
                successStatus: "Stopped \(instance.modelId) on \(instance.backendId)."
            )
        } catch {
            return setState(failedState(prefix: "Stop failed", error: error))
        }
#else
        return setState(.unavailable("SwiftLM engine control is currently available on macOS."))
#endif
    }

    func installBackend(id: String) async -> LocalLLMManagementState {
#if os(macOS)
        do {
            let backend = try await client.installBackend(id: id)
            return await loadOverview(
                mode: host == nil ? .connected : .embedded,
                successStatus: "Installed \(backend.kind.rawValue)."
            )
        } catch {
            return setState(failedState(prefix: "Runtime install failed", error: error))
        }
#else
        return setState(.unavailable("SwiftLM runtime installation is currently available on macOS."))
#endif
    }

#if os(macOS)
    private func loadOverview(mode: LocalLLMControlPlaneMode, successStatus: String) async -> LocalLLMManagementState {
        do {
            let overview = try await client.fetchOverview()
            return setState(snapshot(from: overview, mode: mode, statusLine: successStatus))
        } catch {
            return setState(.disconnected(
                message: "SwiftLM control plane is not reachable at \(Self.defaultBaseURLString).",
                error: describe(error)
            ))
        }
    }

    private func snapshot(
        from overview: AppOverview,
        mode: LocalLLMControlPlaneMode,
        statusLine: String
    ) -> LocalLLMManagementState {
        LocalLLMManagementState(
            mode: mode,
            statusLine: statusLine,
            baseURL: overview.developerAPI.baseURL,
            health: overview.health.status,
            developerKeyPreview: overview.developerAPI.currentKeyPreview,
            hardware: LocalLLMHardwareSummary(
                chipFamily: overview.hardware.chipFamily,
                unifiedMemory: byteCount(overview.hardware.totalMemoryBytes, style: .memory),
                freeDisk: byteCount(overview.hardware.freeDiskBytes, style: .file),
                gpuCores: overview.hardware.gpuCores > 0 ? "\(overview.hardware.gpuCores)" : "Unavailable",
                osVersion: overview.hardware.osVersion
            ),
            backends: overview.backends.map(backendSummary),
            models: overview.models.map(modelSummary),
            activeEngines: overview.activity.activeInstances.map(engineSummary),
            recommendedImport: .current(),
            lastError: nil,
            isWorking: false
        )
    }

    private func backendSummary(_ backend: BackendDetection) -> LocalLLMBackendSummary {
        LocalLLMBackendSummary(
            id: backend.id,
            kind: backend.kind.rawValue,
            status: backend.status.rawValue,
            version: backend.version ?? "unknown",
            runtimePath: backend.runtimePath ?? "not installed",
            capabilities: backend.capabilities
        )
    }

    private func modelSummary(_ model: ModelRecord) -> LocalLLMModelSummary {
        var capabilities: [String] = []
        if model.capabilities.supportsChat {
            capabilities.append("Chat")
        }
        if model.capabilities.supportsResponses {
            capabilities.append("Responses")
        }
        if model.capabilities.supportsEmbeddings {
            capabilities.append("Embeddings")
        }
        if model.capabilities.supportsVision {
            capabilities.append("Vision")
        }
        if model.capabilities.supportsTools {
            capabilities.append("Tools")
        }
        if model.capabilities.supportsStructuredOutputs {
            capabilities.append("Structured output")
        }

        return LocalLLMModelSummary(
            id: model.id,
            displayName: model.ref.displayName,
            source: "\(model.ref.sourceKind.rawValue): \(model.ref.sourceRef)",
            family: model.family ?? "unknown",
            architecture: model.ref.architecture ?? model.tokenizerFamily ?? "unknown",
            quantization: model.ref.quantization ?? "unknown",
            status: model.status.rawValue,
            sizeOnDisk: byteCount(model.sizeOnDiskBytes, style: .file),
            contextWindow: model.defaultContextWindow.map(String.init) ?? "unknown",
            capabilities: capabilities.isEmpty ? ["Uninspected"] : capabilities,
            warnings: model.capabilities.warnings + (model.lastValidation?.warnings ?? []),
            validatedForNativeChat: model.lastValidation.map {
                $0.modelId == model.id && $0.backendId == BackendKind.mlxNative.rawValue &&
                $0.supportsLoad && $0.supportsChat && !$0.needsCustomChatTemplate &&
                ($0.riskTier == .safe || $0.riskTier == .caution)
            } ?? false
        )
    }

    private func engineSummary(_ activity: InstanceActivity) -> LocalLLMEngineSummary {
        LocalLLMEngineSummary(
            id: activity.instanceId,
            modelID: activity.modelId,
            backendID: activity.backendId,
            queueDepth: "\(activity.queueDepth)",
            outputTokensPerSecond: activity.outputTokPerSecP50.map { String(format: "%.1f tok/s", $0) } ?? "unknown",
            peakMemory: activity.peakMemoryBytes.map { byteCount($0, style: .memory) } ?? "unknown",
            isWarm: activity.isWarm
        )
    }
#endif

    private func failedState(prefix: String, error: Error) -> LocalLLMManagementState {
        var state = currentState
        state.statusLine = "\(prefix): \(error.localizedDescription)"
        state.lastError = describe(error)
        state.isWorking = false
        return state
    }

    private func setState(_ state: LocalLLMManagementState) -> LocalLLMManagementState {
        currentState = state
        return state
    }

    private func describe(_ error: Error) -> String {
        let nsError = error as NSError
        var parts = [
            "domain=\(nsError.domain)",
            "code=\(nsError.code)",
            "description=\(nsError.localizedDescription)"
        ]
        if let reason = nsError.localizedFailureReason, reason.isEmpty == false {
            parts.append("reason=\(reason)")
        }
        return parts.joined(separator: " ")
    }
}

private func byteCount(_ bytes: Int64, style: ByteCountFormatter.CountStyle) -> String {
    ByteCountFormatter.string(fromByteCount: bytes, countStyle: style)
}
