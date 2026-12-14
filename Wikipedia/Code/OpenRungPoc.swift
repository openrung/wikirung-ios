#if canImport(OpenRung)
import Foundation
import OpenRung
import WMF
import WMFData

/// OpenRung proof of concept: everything this copy adds to the app, in one file.
///
/// The integration proper is `start()` down to the line that sets `basicService`. The rest is
/// for testing, and only in debug builds: a mode kept across launches, a request that shows
/// which address the app's requests come from, and a log.
enum OpenRungPoc {
    // A wildcard does not include its own suffix, and the app uses both bare names: the default
    // site, and the metrics API (page history) on wikimedia.org.
    static let hosts = ["wikipedia.org", "*.wikipedia.org", "wikimedia.org", "*.wikimedia.org"]

    static func start() {
        let mode = chosenMode()
        do {
            let running = try OpenRung.start(OpenRungConfig(hosts: hosts, mode: mode, telemetry: false, logger: logger))
            log("started in \(mode.rawValue): \(running ? "running" : "cannot run here")")
        } catch {
            log("refused: \(error.localizedDescription)")
        }

        // The app picks a session in two places. `Session` makes the one nearly everything uses,
        // the article web view included.
        Session.configureForOpenRung = { $0.openRung() }
        Session.taskDidFinishForOpenRung = taskDidFinish
        // The data controllers in WMFData use the shared session, which cannot be configured,
        // so they get one made the same way, with the helper applied.
        let configuration = URLSessionConfiguration.default
        configuration.openRung()
        let session = URLSession(configuration: configuration, delegate: TaskWatch(), delegateQueue: nil)
        WMFDataEnvironment.current.basicService = WMFBasicService(urlSession: session)

        #if DEBUG
        Task {
            for await state in OpenRung.states { log("state: \(state.rawValue)") }
        }
        if ["yes", "true", "1"].contains(launchArgument("OpenRungProbe")?.lowercased() ?? "") {
            for delay in [5.0, 20.0, 40.0] {
                DispatchQueue.main.asyncAfter(deadline: .now() + delay) { probe() }
            }
        }
        #endif
    }

    /// Every finished task of the two sessions comes through here. The SDK acts only on a TLS
    /// handshake failure for a declared host; nothing is retried.
    private static func taskDidFinish(_ task: URLSessionTask, _ metrics: URLSessionTaskMetrics) {
        if let error = task.error {
            OpenRung.reportFailure(error)
        }
        #if DEBUG
        let request = task.currentRequest ?? task.originalRequest
        let transaction = metrics.transactionMetrics.last
        let outcome: String
        if let error = task.error as NSError? {
            outcome = "error \(error.code)"
        } else {
            outcome = "\((task.response as? HTTPURLResponse)?.statusCode ?? 0)"
        }
        let path: String
        switch transaction {
        case nil: path = "no-connection"
        case let transaction? where transaction.resourceFetchType == .localCache: path = "from-cache"
        case let transaction?: path = transaction.isProxyConnection ? "sdk-proxy" : "outside-sdk"
        }
        log("request \(request?.httpMethod ?? "?") \(request?.url?.host ?? "?")\(String((request?.url?.path ?? "").prefix(48))) -> \(outcome) \(transaction?.networkProtocolName ?? "-") \(path) \(Int(metrics.taskInterval.duration * 1000)) ms")
        #endif
    }

    private final class TaskWatch: NSObject, URLSessionTaskDelegate {
        func urlSession(_ session: URLSession, task: URLSessionTask, didFinishCollecting metrics: URLSessionTaskMetrics) {
            OpenRungPoc.taskDidFinish(task, metrics)
        }
    }

    // MARK: Testing only

    /// `-OpenRungMode auto|always|off` on the command line that launches the app, kept for later
    /// launches. Only whoever launches a debug build can set it; no other app can.
    private static func chosenMode() -> OpenRungMode {
        #if DEBUG
        let key = "OpenRungPocMode"
        if let mode = launchArgument("OpenRungMode").flatMap(OpenRungMode.init(rawValue:)) {
            UserDefaults.standard.set(mode.rawValue, forKey: key)
            return mode
        }
        if let kept = UserDefaults.standard.string(forKey: key).flatMap(OpenRungMode.init(rawValue:)) {
            return kept
        }
        #endif
        return .auto
    }

    private static let logger: (@Sendable (String) -> Void)? = {
        #if DEBUG
        return { line in OpenRungPoc.log("sdk: \(line)") }
        #else
        return nil
        #endif
    }()

    #if DEBUG
    private static func launchArgument(_ name: String) -> String? {
        let arguments = ProcessInfo.processInfo.arguments
        guard let index = arguments.firstIndex(of: "-" + name), index + 1 < arguments.count else {
            return nil
        }
        return arguments[index + 1]
    }

    /// Asks the wiki who the app is, through the app's own session. For a reader who is not
    /// logged in the answer names the address the request came from.
    private static func probe() {
        // A new URL every time and no cache, so the answer can only come from the network: the
        // app's session otherwise answers a failed request from its cache.
        let unique = Int(Date().timeIntervalSince1970 * 1000)
        guard let url = URL(string: "https://en.wikipedia.org/w/api.php?action=query&meta=userinfo&format=json&requestid=\(unique)") else {
            return
        }
        let session = MWKDataStore.shared().session
        let request = session.request(with: url, method: .get, cachePolicy: .reloadIgnoringLocalAndRemoteCacheData)
        session.dataTask(with: request) { data, _, error in
            if let error {
                log("probe failed: \((error as NSError).code) \(error.localizedDescription)")
            } else {
                log("probe: \(String(data: data ?? Data(), encoding: .utf8) ?? "")")
            }
        }?.resume()
    }
    #endif

    private static func log(_ line: String) {
        #if DEBUG
        NSLog("OpenRungPoc: %@", line)
        #endif
    }
}
#endif
