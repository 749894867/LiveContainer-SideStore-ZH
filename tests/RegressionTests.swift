import Foundation
import SideSign

struct ALTProvisioningProfile {
    let creationDate: Date
    let expirationDate: Date
    init(_ created: TimeInterval, _ expires: TimeInterval) {
        creationDate = Date(timeIntervalSinceReferenceDate: created)
        expirationDate = Date(timeIntervalSinceReferenceDate: expires)
    }
}

enum OperationError: Error { case invalidParameters(String) }

final class TestApp {
    struct Context { let targetBundleIdentifier = "main" }
    let context = Context()
    var refreshedDate = Date.distantPast
    var expirationDate = Date.distantPast
    func reconcileSelfFromSelfBinary(installedApp: TestApp, localAppBundle: ALTProvisioningProfile,
                                     serialNumber: String) {
        installedApp.update(provisioningProfile: localAppBundle)
    }
    func check(_ expected: ALTProvisioningProfile) {
        precondition(refreshedDate == expected.creationDate && expirationDate == expected.expirationDate)
    }
}

// Isolate the state machine from all system preferences.
private final class MemoryDefaults: UserDefaults, @unchecked Sendable {
    private var entries: [String: Int] = [:]
    override func integer(forKey key: String) -> Int { entries[key] ?? 0 }
    override func set(_ value: Int, forKey key: String) { entries[key] = value }
    override func removeObject(forKey key: String) { entries[key] = nil }
}

@main struct RegressionTests {
    static func dates() throws {
        let app = TestApp()
        let embedded = ALTProvisioningProfile(1, 500)
        let main = ALTProvisioningProfile(20, 700)
        let widget = ALTProvisioningProfile(30, 900)
        app.restart(embedded)
        app.check(embedded)
        do {
            try app.accept(["widget": widget])
            preconditionFailure("An extension cannot replace a missing main profile")
        } catch OperationError.invalidParameters { app.check(embedded) }
        try app.accept(["widget": widget, "main": main])
        app.check(main)
        app.restart(embedded)
        app.check(main)
        let newer = ALTProvisioningProfile(40, 800)
        app.restart(newer)
        app.check(newer)
        print("PASS: main profile, missing profile, refreshed dates and restart")
    }

    @MainActor static func main() throws {
        try dates()
        typealias Policy = SessionExpiryPolicy
        let exact = "Your session has expired. Please log in."
        for message in [exact, "  " + exact.uppercased() + "\n", "Your session has expired",
                        "Your session has expired. Please sign in again.", "您的会话已过期。请重新登录。"] {
            precondition(Policy.isExpired(ServerError.underlyingError(code: -1, message: message)))
        }
        precondition(Policy.isExpired(ServerError.underlyingError(code: 1100, message: exact)))
        let negatives: [Error] = [
            URLError(.networkConnectionLost), URLError(.timedOut), CancellationError(),
            ServerError.underlyingError(code: -1, message: "The network connection was lost."),
            ServerError.underlyingError(code: 401, message: "Unauthorized"),
            ServerError.underlyingError(code: 403, message: "Access denied"),
            ServerError.underlyingError(code: 1100, message: "Profile expired."),
            ServerError.underlyingError(code: 401, message: "Your sign-in session expired or is unauthorized."),
            ServerError.underlyingError(code: -1, message: "The signing certificate has expired."),
            ServerError.underlyingError(code: -1, message: "Anisette session expired."),
            ServerError.underlyingError(code: 503, message: "Bad Gateway"),
            ServerError.underlyingError(code: -20970, message: "Unable to sign in."),
            ServerError.underlyingError(code: -29004, message: "Invalid client"),
            ServerError.invalidResponseFormat(rawPayload: exact),
            ServerError.badServerResponse(reason: exact, jsonPayload: exact),
            NSError(domain: "other", code: -1, userInfo: [NSLocalizedDescriptionKey: exact])
        ]
        for error in negatives { precondition(!Policy.isExpired(error) && !Policy.alreadyHandled(error)) }
        precondition(Policy.alreadyHandled(Policy.localizedError))
        precondition(Policy.identifier != Policy.testIdentifier)
        let store = MemoryDefaults()
        let state = SessionReminderState(store: store)
        precondition(!state.needsLogin)
        let ticket = state.reserve()!
        precondition(state.needsLogin && state.reserve() == nil)
        state.finish(ticket, accepted: false)
        let next = state.reserve()!
        state.finish(next, accepted: true)
        precondition(state.reserve() == nil)
        let relaunched = SessionReminderState(store: store)
        precondition(relaunched.needsLogin && relaunched.reserve() == nil)
        relaunched.reset()
        precondition(!relaunched.needsLogin)
        let stale = relaunched.reserve()!
        relaunched.reset()
        relaunched.finish(stale, accepted: true)
        precondition(!relaunched.needsLogin && relaunched.reserve() != nil)
        print("PASS: 6 expiry cases, \(negatives.count) negatives, deduplication, retry, relaunch and reset")
    }
}
