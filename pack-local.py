"""Package two local archives using the pinned LiveContainer workflow's layout."""
from pathlib import Path
import hashlib, os, plistlib, shutil, subprocess, tempfile, zipfile, struct

root = Path(__file__).resolve().parent
lc, ss = root / "LiveContainer", root / "SideStore"
stage = Path(tempfile.mkdtemp(prefix="package-",dir=root))
payload = stage / "Payload"
app = payload / "LiveContainer.app"
embedded = app / "Frameworks/SideStoreApp.framework"
name = "LiveContainer-SideStore-3.8.18-zh.3.ipa"
def run(*args, cwd=stage):
    subprocess.run([str(s) for s in args], cwd=cwd, check=True)

def plist(file):
    return plistlib.loads(file.read_bytes())

def write_plist(file, data):
    fmt = plistlib.FMT_BINARY if file.read_bytes().startswith(b'bplist') else plistlib.FMT_XML
    file.write_bytes(plistlib.dumps(data,fmt=fmt,sort_keys=False))

def sign_adhoc(binary,entitlements=None):
    run("ldid","-S"+(str(entitlements) if entitlements else ""),binary)
    if entitlements:
        actual = plistlib.loads(subprocess.check_output(["ldid","-e",str(binary)]))
        assert actual == plist(entitlements), binary

def treecopy(source,target):
    assert source.is_dir() and not target.exists(),source
    shutil.copytree(source,target,copy_function=shutil.copy,ignore=shutil.ignore_patterns(".DS_Store","._*"))

def zip_payload(folder,out):
    assert not out.exists()
    run("/usr/bin/zip","-X","-q","-r",out,"Payload","-x","*/._*","*/.DS_Store","__MACOSX/*",cwd=folder)
    with zipfile.ZipFile(out) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(set(archive.namelist()))
        assert all(n.startswith('Payload/') and '..' not in Path(n).parts for n in archive.namelist())
        assert not any(n.lower().endswith(('.p12','.pfx','.mobileprovision','.mobiledevicepairing','.pem','.key')) for n in archive.namelist())

treecopy(lc/"archive.xcarchive/Products/Applications/LiveContainer.app",app)
treecopy(ss/"SideStore.xcarchive/Products/Applications/SideStore.app",embedded)
assert (app/"Frameworks/SideStoreSupport.framework").is_dir()
info=plist(app/'Info.plist')
assert info["CFBundleShortVersionString"]=="3.8.18" and info["CFBundleIdentifier"]=="com.kdt.livecontainer"
assert '527ea7e' in info['LCVersionInfo']
assert plist(embedded/'Info.plist')['CFBundleIdentifier']=='com.SideStore.SideStore'
assert info['CFBundleURLTypes'][0]['CFBundleURLSchemes']==['livecontainer']
info['ALTAppGroups']=['group.com.SideStore.SideStore']
info['CFBundleURLTypes'][1:1]=[
    dict(CFBundleURLName='com.kdt.livecontainer.sidestoreurlscheme',CFBundleURLSchemes=['sidestore']),
    dict(CFBundleURLName='com.kdt.livecontainer.sidestorebackupurlscheme',CFBundleURLSchemes=['sidestore-com.kdt.livecontainer'])]
for key in ('INIntentsSupported','NSUserActivityTypes'):
    info[key]=['RefreshAllIntent','ViewAppIntent']
write_plist(app/'Info.plist',info)
settings=app/'Settings.bundle/Root.plist'
for field in ('Type string PSToggleSwitchSpecifier', 'Title string Open SideStore',
              'Key string LCOpenSideStore', 'DefaultValue bool false'):
    run('/usr/libexec/PlistBuddy','-c','Add :PreferenceSpecifiers:3:'+field,settings)
assert any(x.get('Key')=='LCOpenSideStore' for x in plist(settings)['PreferenceSpecifiers'])

# Work only on copies, leaving both Xcode archives untouched.
backupdir=stage/'backup'
backupdir.mkdir()
run('/usr/bin/unzip','-q',embedded/'SideBackup.ipa','-d',backupdir)
sign_adhoc(backupdir/'Payload/SideBackup.app/SideBackup',ss/'SideBackup/SideBackup.entitlements')
zip_payload(backupdir,backupdir/'SideBackup.ipa')
os.replace(backupdir/'SideBackup.ipa',embedded/'SideBackup.ipa')
side=embedded/'SideStore'
sign_adhoc(side,ss/'AltStore/Resources/ReleaseEntitlements.plist')
widget=embedded/'PlugIns/AltWidgetExtension.appex'
sign_adhoc(widget/'AltWidgetExtension',ss/'AltWidget/Resources/ReleaseEntitlements.plist')
converted=embedded/'SideStore.dylib'
run(root/'bin/dylibify',side,converted)
assert struct.unpack_from('<I',converted.read_bytes(),12)[0]==6
os.replace(converted,side)
sign_adhoc(side)
shutil.copy(lc/'.github/sidelc/LCAppInfo.plist',embedded)
for intent in ['Intents.intentdefinition','ViewApp.intentdefinition']:
    shutil.copy(embedded/intent,app/intent)
treecopy(embedded/'Metadata.appintents',app/'Metadata.appintents')
actions=app/'Metadata.appintents/extract.actionsdata'
actions.write_bytes(actions.read_bytes().replace(b'9SideStore20RefreshAllAppsIntentV',b'16SideStoreSupport20RefreshAllAppsIntentV')
    .replace(b'9SideStore26RefreshAllAppsWidgetIntentV',b'16SideStoreSupport26RefreshAllAppsWidgetIntentV'))
live_widget=app/'PlugIns/LiveWidgetExtension.appex'
widget.rename(live_widget)
winfo=plist(live_widget/'Info.plist')
winfo['CFBundleIdentifier']='com.kdt.livecontainer.LiveWidget'
winfo['CFBundleExecutable']='LiveWidgetExtension'
write_plist(live_widget/'Info.plist',winfo)
(live_widget/'AltWidgetExtension').rename(live_widget/'LiveWidgetExtension')
sign_adhoc(live_widget/'LiveWidgetExtension',lc/'.github/sidelc/LiveWidgetExtension_adhoc.xml')
data=side.read_bytes()
# Swift can inline short string literals in instructions. Check the key in
# the exact pinned build input, and the longer request strings in the executable.
assert '@KeychainItem(key: "adiPb.client-v2")' in (ss/'AltStore/Core/Components/Keychain.swift').read_text()
for key in [b'X-Apple-I-SRL-NO',b'X-Apple-I-Client-Bundle-Id',b'X-Apple-Client-App-Name',b'https://ani.sidestore.io',b'https://new.ani.sidestore.io',b'https://mac-ani.jkcoxson.com']:
    assert key in data, key
for key in [b'SignInFailover',b'https://ani.jkcoxson.com',b'anisette.lillq.me',b'ani.846969.xyz',b'ani.sidestore.app',b'ani.sidestore.zip']:
    assert key not in data, key
assert len(list((app/'PlugIns').glob('*.appex')))==4
assert not any(marker in data.lower() for marker in (b"unicorn", b"qemu", b"anisette_core"))
shutil.copyfile(root/"ThirdPartyNotices.txt",app/"ThirdPartyNotices.txt")
zip_payload(stage,stage/name)
print(name,hashlib.sha256((stage/name).read_bytes()).hexdigest())
os.replace(stage/name,root/name)
