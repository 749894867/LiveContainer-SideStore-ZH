"""Check iOS call sites and extract the production Swift used by the macOS tests."""
from pathlib import Path
import re
import sys

out = Path(sys.argv[1])
src = Path("SideStore")
ops = "SideStore/Core/Operations/"


def read(path):
    return (src / path).read_text(encoding="utf-8")


def ordered(text, *tokens):
    """Check the expected sequence, ignoring line comments and spacing."""
    text = " ".join(re.sub(r"//[^\n]*", "", text).split())
    for token in tokens:
        offset = text.find(token)
        if offset < 0:
            raise SystemExit(f"Missing or out of order: {token}")
        text = text[offset + len(token):]


def extract(text, start, end):
    first = text.index(start)
    return text[first:text.index(end, first) + len(end)]


errors = read("Dependencies/SideSign/Sources/Models/Errors.swift")
server = extract(errors, "public enum ServerError:", "\n}")
(out / "ServerError.swift").write_text("import Foundation\n" + server, encoding="utf-8")

fetch = read(ops + "PipelineOperations/FetchProvisioningProfilesOperation.swift")
ordered(fetch, "let effectiveBundleId = self.context.targetBundleIdentifier",
        "[effectiveBundleId: overrideProfile]", "[effectiveBundleId: profile]")
refresh = read(ops + "PipelineOperations/RefreshAppOperation.swift")
ordered(refresh, "try await installProvisioningProfiles(p.value.data)", "catch {",
        "throw error", "try await dbContext.perform", "try self.updateInstalledApp(",
        "guard let mainProfile = profiles[self.context.targetBundleIdentifier] else {",
        "throw OperationError.invalidParameters", "installedApp.update(provisioningProfile: mainProfile)",
        "profiles[installedExtension.bundleIdentifier]", "installedExtension.update(provisioningProfile:")
runner = read(ops + "PipelineRunner.swift")
ordered(runner, "let result = try await self.performPipeline(", "try await dbContext.perform",
        "if hasChanges {", "try dbContext.save()", "group.set(.success(result)",
        "await WidgetDataManager.publishCurrentInstalledApps(in: dbContext)")
ui = read("SideStore/Views/Components/AppInfoView.swift")
ordered(ui, "@ObservedObject var installedApp: InstalledApp",
        'InfoRow(label: "到期时间", value: formatDate(installedApp.expirationDate))',
        'InfoRow(label: "上次续签时间", value: formatDate(installedApp.refreshedDate))',
        'if isSideStoreSelf { Text("安装包内的原始描述文件")', "isEmbeddedSelf: isSideStoreSelf",
        "formatter.timeStyle = .medium", "if isEmbeddedSelf {", "formatter.timeStyle = .medium")

# Run the real dictionary lookup, model date assignment and startup reconciliation
# against simple stand-ins instead of initializing Core Data or a signed bundle.
update = extract(read("AltStore/Core/Model/InstalledApp.swift"),
                 "func update(provisioningProfile: ALTProvisioningProfile)", "\n    }")
apply = extract(refresh, "guard let mainProfile =", "installedApp.update(provisioningProfile: mainProfile)")
restore = extract(read("AltStore/Core/Model/DatabaseManager/DatabaseManager.swift"),
                  "let cachedRefreshedDate = installedApp.refreshedDate", "\n            }")
fixture = """
import Foundation
extension TestApp {
    %s
    func accept(_ profiles: [String: ALTProvisioningProfile]) throws {
        let installedApp = self
        %s
    }
    func restart(_ localAppBundle: ALTProvisioningProfile) {
        let installedApp = self
        let serialNumber = ""
        %s
    }
}
""" % (update, apply, restore)
(out / "Dates.swift").write_text(fixture, encoding="utf-8")

ordered(runner, "if case .refresh = operation, SessionExpiryPolicy.isExpired(error) {",
        "await SessionExpiryReminder.report()", "displayError = SessionExpiryPolicy.localizedError",
        "group.set(.failure(mappedError)")
ordered(read(ops + "StandaloneOperations/BackgroundRefreshAppsOperation.swift"),
        "if SessionExpiryPolicy.alreadyHandled(error) { return }")
ordered(read("SideStore/Core/Auth/AuthManager.swift"), "func signOut(",
        "await SessionExpiryReminder.clear()", "let result = try await signInOperation.execute()",
        "await SessionExpiryReminder.clear()")
notice = read("SideStore/Core/SessionExpiryReminder.swift")
ordered(notice, "static func report()", "state.reserve()", "try await center.add(request(test: false))",
        "static func showOptions(", "try await center.add(request(test: true))")
if re.search(r"\b(signIn|signOut|authenticate|revokeCertificate|open)\s*\(|\b(Keychain|URLSession)\b", notice):
    raise SystemExit("Unexpected account, URL, or network operation in the reminder")
print("PASS: refresh, storage, UI and reminder call sites")
