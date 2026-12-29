"""Verify the embedded UI in an already packed local IPA. Requires Python 3 only."""
from pathlib import Path
from zipfile import ZipFile
import hashlib,plistlib,sys
root=Path(__file__).resolve().parent
path=Path(sys.argv[1]) if len(sys.argv)>1 else root/'LiveContainer-SideStore-3.8.18-zh.3.ipa'
app="Payload/LiveContainer.app/"
side=app+"Frameworks/SideStoreApp.framework/"
def contains(text,data):
    return any(text.encode(enc) in data for enc in ('utf-8','utf-16-le','utf-16-be'))
with ZipFile(path) as ipa:
    assert ipa.testzip() is None
    assert not any(i.filename.lower().endswith(('.p12','.pfx','.mobileprovision','.mobiledevicepairing','.pem','.key')) for i in ipa.infolist())
    meta=plistlib.loads(ipa.read(app+'Info.plist'))
    assert meta['CFBundleShortVersionString']=='3.8.18'
    info=plistlib.loads(ipa.read(side+'Info.plist'))
    print('Embedded version:', info['CFBundleShortVersionString'])
    assert info['CFBundleIdentifier']=='com.SideStore.SideStore'
    assert info['ALTAnisetteURL']=='https://ani.sidestore.io'
    data=ipa.read(side+'SideStore')
    for tag in ['https://ani.sidestore.io','https://new.ani.sidestore.io','https://mac-ani.jkcoxson.com','X-Apple-I-SRL-NO','X-Apple-I-Client-Bundle-Id','X-Apple-Client-App-Name','gsa.apple.com']:
        assert tag.encode() in data,tag
    for tag in ['SignInFailover','https://ani.jkcoxson.com','anisette.lillq.me','ani.846969.xyz','ani.sidestore.app','ani.sidestore.zip']:
        assert tag.encode() not in data,tag
    assert not any(marker in data.lower() for marker in (b'unicorn', b'qemu', b'anisette_core'))
    notices=ipa.read(app+'ThirdPartyNotices.txt')
    assert notices==(root/'ThirdPartyNotices.txt').read_bytes()
    source=b'https://github.com/749894867/LiveContainer-SideStore-ZH/releases/tag/v3.8.18-zh.3'
    assert source in notices and source in ipa.read(app+'Frameworks/LiveContainerSwiftUI.framework/LiveContainerSwiftUI')
    print('PASS source offer, bundled notices, remote-only build')
    labels=['SideStore 登录会话已过期','会话过期提醒','发送测试通知','安装包内的原始描述文件','保存自定义地址','自定义服务器地址','删除自定义地址','localAnisette.manualOrigin.v1','HTTPS 根地址（可带端口）','Apple 登录失败（-29004）','Apple 登录失败（-20970）','保留证书并继续','登录和续签只使用你选中的服务器，已关闭自动轮换。mac-ani.jkcoxson.com 由第三方运营，选用后会接收设备认证数据。','你尚未登录。','Anisette 认证服务器','EMProxy (WireGuard) 服务器','已达到证书数量上限','无线局域网已连接']
    for text in labels:
        assert contains(text,data),text
    nibs=[n for n in ipa.namelist() if n.startswith(side) and n.endswith('.nib')]
    assert nibs
    nibdata=b''.join(ipa.read(n) for n in nibs)
    story=['欢迎使用 SideStore','登录 Apple 账户即可开始使用。','全部续签','我的应用','配对文件管理','证书管理','健康检查']
    for text in story:
        assert contains(text,nibdata),text
    print('PASS',len(labels),'compiled strings and',len(story),'UI labels across',len(nibs),'nibs')
print('SHA-256',hashlib.sha256(path.read_bytes()).hexdigest())
