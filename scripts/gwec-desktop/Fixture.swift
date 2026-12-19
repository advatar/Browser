import AppKit

// Local synthetic window only. No Apple Events, network or global event taps.
@MainActor
final class Review: NSObject {
    let button = NSButton(title: "Mark reviewed", target: nil, action: nil)
    let status = NSTextField(labelWithString: "Pending")
    let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 340, height: 155),
                          styleMask: [.titled, .closable], backing: .buffered, defer: false)

    override init() {
        super.init()
        window.title = "Review"
        window.isReleasedWhenClosed = false
        button.target = self
        button.action = #selector(mark)
        button.frame = NSRect(x: 45, y: 32, width: 250, height: 36)
        status.frame = NSRect(x: 45, y: 93, width: 250, height: 24)
        window.contentView?.addSubview(status)
        window.contentView?.addSubview(button)
        window.center()
    }

    @objc func mark() {
        guard button.isEnabled else { return }
        status.stringValue = "Reviewed"
        button.isEnabled = false
    }
}

let app = NSApplication.shared
app.setActivationPolicy(.regular)
let review = Review()
if CommandLine.arguments.contains("--self-test") {
    precondition(review.status.stringValue == "Pending")
    review.button.performClick(nil)
    precondition(review.status.stringValue == "Reviewed" && !review.button.isEnabled)
    print("AppKit self-test passed")
} else {
    NotificationCenter.default.addObserver(forName: NSWindow.willCloseNotification,
        object: review.window, queue: .main) { _ in
        DispatchQueue.main.async { NSApplication.shared.terminate(nil) }
    }
    review.window.makeKeyAndOrderFront(nil)
    app.activate(ignoringOtherApps: true)
    app.run()
}
