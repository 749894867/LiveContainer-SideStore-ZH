"""Exercise the actual policy and two new header assignments with offline fixtures."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import os

here = Path(__file__).resolve().parent
package = here / "AnisetteKit"
manifest = (package / "Package.swift").read_text()
assert 'binaryTarget' not in manifest and 'path: "Sources"' in manifest
for file in (package / "Sources").glob("*.swift"):
    code = file.read_text()
    assert "import anisette_core" not in code and "UnicornAnisetteDataProvider" not in code
assert "guard let resolvedProvider = provider, !resolvedProvider.requiresLocalLibraries" in (package / "Sources/AnisetteClient.swift").read_text()
side = here / "SideStore"
sign = side / "Dependencies" / "SideSign" / "Sources"
auth = (sign / "DeveloperPortal/Authentication.swift").read_text()
http = (sign / "Anisette/RemoteAnisetteDataProvider.swift").read_text()
manager = (sign / "Anisette/AnisetteDataManager.swift").read_text()
policy = http[http.index("public enum OfficialAnisette"):http.index("public struct RemoteAnisetteDataProvider")]
serialPolicy = auth[auth.index("private func loginSerial"):auth.index("private enum PushedCodeState")]
assert auth.count('"X-Apple-I-SRL-NO": loginSerial(') == 2
assert auth.count('forHTTPHeaderField: "X-Apple-I-SRL-NO"') == 1
keychain = (side / 'AltStore/Core/Components/Keychain.swift').read_text()
assert keychain.count('key: "adiPb.client-v2"') == 1 and 'key: "identifier"' in keychain
assert 'key: "signingCertificate"' in keychain and 'key: "appleIDPassword"' in keychain
assert 'defaultDeviceSerialNumber   = "C02000000000"' in (side / 'SideStore/AppConstants.swift').read_text()
assignment = auth[auth.index("        // isideload 1.0.1"):auth.index("        if let allHeaders",auth.index("        // Identify SideStore"))]
assert "URLSession.shared" not in http+manager
assert "OfficialAnisette.session.webSocketTask" in http
assert http.count("OfficialAnisette.servers.contains(serverURL.absoluteString)") == 2
assert "guard case .remote(let approved)" in manager
assert "SignInFailover" not in auth
assert 'let requestURL = Constants.URLs.grandSlamAuth' in auth
assert 'https://gsa.apple.com/grandslam/GsService2' in (sign / 'Constants.swift').read_text()
assert '[UserDefaults.standard.menuAnisetteURL]' in (side / 'SideStore/Core/Anisette/AnisetteServersManager.swift').read_text()
assert 'OfficialAnisette.data(for: request)' in (side / 'SideStore/Views/Settings/Advanced/Anisette/AnisetteDataView.swift').read_text()

prefs = (side / "AltStore/Core/Extensions/UserDefaults+AltStore.swift").read_text()
rotation = prefs.split("var disableAnisetteRotation: Bool {")[1].split("@objc")[0]
assert 'get { true }' in rotation and 'self.set(true, forKey: #function)' in rotation
assert '#keyPath(UserDefaults.disableAnisetteRotation): true' in prefs
provider = (side / 'SideStore/Core/Anisette/AnisetteProvider.swift').read_text()
assert 'disableAnisetteRotation ? [servers[startIndex]] : servers' in provider
assert 'OfficialAnisette.selected(self.string(forKey: #function))' in prefs
assert 'Keychain.shared[adiFor: origin]' in provider
assert 'UserDefaults.standard.menuAnisetteURL =' not in provider
assert 'OfficialAnisette.builtIn.prefix(2).contains(origin)' in keychain
# The 15-byte ADI key can be stored in Swift instructions, not the string table.
# Exercise the real subscript against an in-memory test double instead.
cacheLogic = keychain[keychain.index("    public subscript(adiFor"):keychain.index('    @KeychainItem(key: "deviceUDID")')]
assert cacheLogic.count('"adiPb.local-v1." + origin') == 2
program = """import Foundation
""" + policy.replace("UserDefaults.standard", 'UserDefaults(suiteName: "local-SideStore-unit-test-\\(ProcessInfo.processInfo.processIdentifier)")!') + serialPolicy + """
final class MemoryVault {
    var data = [String:String]()
    func synchronizable(_ sync: Bool) -> MemoryVault { precondition(!sync); return self }
    func getString(_ key: String) throws -> String? { data[key] }
    subscript(_ key: String) -> String? {
        get { data[key] }
        set { data[key] = newValue }
    }
}
final class CacheTest {
    let keychain = MemoryVault()
    var adiPb: String? = "previous"
""" + cacheLogic + """
}
struct TestClient { let serialNumber: String }
func checkAuth(_ operation: String?, expected: Bool, serial: String = "0", value: String = "C02000000000") {
    let anisetteData = TestClient(serialNumber: serial)
    var request = URLRequest(url: URL(string: "https://example.invalid")!)
    var requestParameters: [String: any Sendable] = [:]
    if let operation { requestParameters["o"] = operation }
    request.setValue("unchanged", forHTTPHeaderField: "User-Agent")
""" + assignment + """
    precondition(request.value(forHTTPHeaderField: "X-Apple-I-Client-Bundle-Id") == (expected ? "com.SideStore.SideStore" : nil))
    precondition(request.value(forHTTPHeaderField: "X-Apple-Client-App-Name") == (expected ? "SideStore" : nil))
    precondition(request.value(forHTTPHeaderField: "User-Agent") == "unchanged")
    precondition(request.value(forHTTPHeaderField: "X-Apple-I-SRL-NO") == value)
    precondition(request.allHTTPHeaderFields?.count == (expected ? 4 : 2))
}
checkAuth("init", expected: true)
checkAuth("complete", expected: true)
checkAuth("apptokens", expected: false)
checkAuth("unknown", expected: false)
checkAuth(nil, expected: false)
checkAuth("init", expected: true, serial: "")
checkAuth("complete", expected: true, serial: "  0 ")
checkAuth("init", expected: true, serial: "C02000000000")
checkAuth("init", expected: true, serial: "  TEST-LOCAL  ", value: "TEST-LOCAL")
let good = ["https://ani.sidestore.io", "https://new.ani.sidestore.io", "https://mac-ani.jkcoxson.com"]
OfficialAnisette.storeCustomServer(nil)
precondition(OfficialAnisette.servers == good)
for root in good {
    precondition(OfficialAnisette.selected(root) == root)
    for path in ["", "/", "/v3/client_info", "/v3/get_headers"] {
        precondition(OfficialAnisette.allows(URL(string: root + path)))
    }
}
let rejected = ["http://ani.sidestore.io", "https://ani.sidestore.io.bad.invalid",
                "https://ani.sidestore.io@bad.invalid", "https://ani.sidestore.io:9443",
                "https://ani.sidestore.io.", "https://sidestore.io", "https://ani.sidestore.app",
                "http://mac-ani.jkcoxson.com", "https://ani.sidestore.zip",
                "https://ani.jkcoxson.com", "https://anisette.lillq.me",
                "https://mac-ani.jkcoxson.com.other.invalid", "https://mac-ani.jkcoxson.com@other.invalid",
                "https://mac-ani.jkcoxson.com:444", "https://mac-ani.jkcoxson.com.",
                "https://ani.846969.xyz", "file:///tmp/ignored", "https://127.0.0.1", ""]
for value in rejected {
    precondition(!OfficialAnisette.allows(URL(string: value)))
    precondition(OfficialAnisette.selected(value) == good[0])
}
precondition(!OfficialAnisette.allows(nil))
precondition(OfficialAnisette.selected(nil) == good[0])
let named = "https://home.example:6969"
precondition(OfficialAnisette.normalizedOrigin("  HTTPS://Home.Example:6969/ ") == named)
precondition(OfficialAnisette.normalizedOrigin("https://Home.Example:443/") == "https://home.example")
precondition(OfficialAnisette.normalizedOrigin("https://192.168.0.2:1743") == "https://192.168.0.2:1743")
precondition(OfficialAnisette.normalizedOrigin("https://[::1]:6969") == "https://[::1]:6969")
for bad in ["", "https://", "http://home.example", "https://https://home.example",
            "https://home.example/v3/client_info", "https://home.example//", "https://home.example?",
            "https://user@home.example", "https://a:b@home.example", "https://home.example#test",
            "https://home.example:0", "https://home.example:65536", "https://home.example:",
            "https://.home", "https://-name", "https://foo..local", "https://x%2f.com",
            "https://999.1.2.3", "https://home.example/servers.json", "file:///tmp/address"] {
    precondition(OfficialAnisette.normalizedOrigin(bad) == nil, bad)
    OfficialAnisette.storeCustomServer(bad)
    precondition(OfficialAnisette.servers == good)
}
let cache = CacheTest()
precondition(cache[adiFor:good[1]] == "previous")
precondition(cache[adiFor:good[2]] == nil && cache[adiFor:named] == nil)
cache[adiFor:good[2]] = "partner"
cache[adiFor:named] = "local"
precondition(cache[adiFor:good[2]] == "partner" && cache[adiFor:named] == "local")
precondition(cache[adiFor:good[0]] == "previous" && cache[adiFor:"https://another.example"] == nil)
cache[adiFor:named] = nil
precondition(cache[adiFor:good[2]] == "partner" && cache[adiFor:named] == nil)
print("PASS ADI cache isolation with in-memory test values")
precondition(!OfficialAnisette.allows(URL(string:named)))
OfficialAnisette.storeCustomServer(named)
precondition(OfficialAnisette.servers == good + [named])
precondition(OfficialAnisette.selected(good[2]) == good[2])
precondition(OfficialAnisette.selected(named) == named)
precondition(OfficialAnisette.allows(URL(string: named + "/v3/get_headers")))
precondition(!OfficialAnisette.allows(URL(string: named + "@untrusted.example")))
precondition(!OfficialAnisette.allows(URL(string: named + "0/v3/get_headers")))
OfficialAnisette.storeCustomServer("https://another.example")
precondition(OfficialAnisette.servers == good + ["https://another.example"])
precondition(!OfficialAnisette.allows(URL(string:named)))
OfficialAnisette.storeCustomServer(nil)
precondition(OfficialAnisette.servers == good)
print("PASS custom origin, port and IP validation, 20 rejected inputs, edit, delete and manual selection")
let src = URL(string: good[0])!
let session = OfficialAnisette.session
let delegate = session.delegate as! URLSessionTaskDelegate
let task = session.dataTask(with: src)
let redirect = URLRequest(url: URL(string: "https://other.invalid")!)
let response = HTTPURLResponse(url:src, statusCode:307, httpVersion:nil, headerFields:nil)!
let reached = DispatchSemaphore(value: 0)
delegate.urlSession!(session, task:task, willPerformHTTPRedirection:response,
    newRequest:redirect, completionHandler: { approved in precondition(approved == nil); reached.signal() })
precondition(reached.wait(timeout: .now() + 2) == .success)
task.cancel()
session.invalidateAndCancel()
print("PASS 9 offline request cases, 3 selected origins, 19 excluded addresses, empty config, redirect denied")
"""
with TemporaryDirectory(dir=here) as stage:
    tmp=Path(stage)
    (tmp/'main.swift').write_text(program)
    subprocess.run(['/usr/bin/xcrun','swiftc','-swift-version','6','-module-cache-path',str(here/'ModuleCache'),str(tmp/'main.swift'),'-o',str(tmp/'check')], check=True)
    subprocess.run([str(tmp/'check')],check=True)
print("PASS policy consistency and request routing")
