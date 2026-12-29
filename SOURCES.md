# v3.8.18-zh.3 对应源码与重建方法

下载同一 [GitHub Release](https://github.com/749894867/LiveContainer-SideStore-ZH/releases/tag/v3.8.18-zh.3) 的 **Corresponding-Source-3.8.18-zh.3.tar.gz**。这个附件包含修改后的应用源码、编译依赖源码、脚本、许可证及 Rust 来源索引。GitHub 自动生成的 Source code 归档只包含补丁仓库。

## 从锁定版本重建

1. 在 macOS 上准备完整 Xcode、Git、Python 3.9+ 和 ldid。解压后进入 project，先用 bash quick-start.sh check 核对文件，再运行 bash quick-start.sh build。所有检出均在该目录内完成。脚本从表中的固定提交拉取，按其 Git 子模块和 Package.resolved 锁定版本，应用四个补丁。源码快照供审查和修改，重建脚本使用独立的 Git 检出以保留项目的版本信息。需要网络访问 GitHub 与 SwiftPM 依赖。构建和自检不需要个人证书。
2. src 下包含实际使用的修改后源码及子模块。swift 和 native 下提供库源码，排除了无关示例、测试材料、预编译缓存和未参与构建的组件。可用下表中的固定地址补齐完整上游目录。AnisetteKit 的 Native 目录完全退出本版构建。保留上游自带的本地回环示例常量仅供复现，不能用作私人 VPN 密钥。
3. SwiftPM 原生依赖由 Package.swift 的 binaryTarget URL 和 SHA-256 固定。em_proxy v0.9.3 与 idevice v0.1.68-ss-3e55c84 的构建说明见对应 justfile 及发布工作流。rust-sources.tsv 列出依赖包的来源与 SHA-256，包含部分可选和构建依赖。完整解析记录位于各自 Cargo.lock。OpenSSL 包装版本为 3.6.2000，源版本为 3.6.2，构建脚本与源码分别在 native/OpenSSL 和 native/openssl-source。
4. libimobiledevice 及三个子模块保留 LGPL 许可与源码。要替换或重新链接它们，可在独立源码副本中修改 native/libimobiledevice-xcframework 下的库，按其 justfile 安装相应工具并运行 just xcframework。将重建的 libimobiledevice.xcframework 放在 SideStore/Dependencies/minimuxer/DeviceGateway 下，在它的 Package.swift 中将同名 binaryTarget 的 url 和 checksum 改为本地 path。其他框架可同样替换。修改之后在自己的检出中编译，保留原始源码用于比对。脚本对原版差异有校验，主动修改时需为自己的修改更新补丁和摘要。使用自己的签名身份安装重建后的 IPA。
5. 本版修改日期、范围与许可见 CHANGES.md。第三方许可及署名在 ThirdPartyNotices.txt 和各源码目录。系统 SDK 和编译器另行安装。由于构建环境及时间不同，输出字节可能变化。

## 实际版本

| 快照目录 | 上游固定提交 |
| --- | --- |
| src/LiveContainer | [527ea7ec64b4](https://github.com/LiveContainer/LiveContainer/tree/527ea7ec64b4a2ac9de4016cc7d20969a32e81f1) |
| src/LiveContainer/litehook | [a7e9f599d7f0](https://github.com/LiveContainer/litehook/tree/a7e9f599d7f0b3d77008ad62bf10cb10dab6eca9) |
| src/SideStore | [6c257acf15ef](https://github.com/LiveContainer/SideStore/tree/6c257acf15ef95a47759aaf4ff73819d5305d03a) |
| src/SideStore/Dependencies/SideSign | [752d1ef602aa](https://github.com/SideStore/SideSign/tree/752d1ef602aa792a432ffa1e71646dc1ecf7363c) |
| src/SideStore/Dependencies/minimuxer | [f7799c48a95a](https://github.com/SideStore/minimuxer/tree/f7799c48a95a09ec4c94a8df58b0a55e0d8bb2bb) |
| src/dylibify | [5daf713df9fb](https://github.com/LiveContainer/dylibify/tree/5daf713df9fb07724510490c88aa8e00061be14a) |
| src/AnisetteKit | [db8b41022697](https://github.com/mahee96/AnisetteKit/tree/db8b41022697b6c19be8a5f01a1ce834145a2a26) |
| swift/CodeSignKit | [d0c67710fda9](https://github.com/mahee96/CodeSignKit/tree/d0c67710fda9a2646b9e829cb2cf443892728371) |
| swift/GSACryptoKit | [eae2590eaf17](https://github.com/mahee96/GSACryptoKit/tree/eae2590eaf17fe98ce9c76b3ec2bd42b780eb123) |
| swift/KeychainAccess | [e0c7eebc5a44](https://github.com/kishikawakatsumi/KeychainAccess/tree/e0c7eebc5a4465a3c4680764f26b7a61f567cdaf) |
| swift/libdeflate | [da6c7dae03b7](https://github.com/SideStore/libdeflate/tree/da6c7dae03b78dc71af973664575e4209786fbfe) |
| swift/MarkdownKit | [39ea7a3fc7e6](https://github.com/bmoliveira/MarkdownKit/tree/39ea7a3fc7e65bcafe55152592b834859be574a5) |
| swift/Nuke | [30f7a7e72e06](https://github.com/kean/Nuke/tree/30f7a7e72e0607d304fbf69c799474bd5fb6d1ce) |
| swift/RemotePairingKit | [e3f70d16c0c5](https://github.com/mahee96/RemotePairingKit/tree/e3f70d16c0c551540a533a39d540e78e5b0a60a8) |
| swift/SemanticVersion | [ea8eea9d8984](https://github.com/SwiftPackageIndex/SemanticVersion/tree/ea8eea9d89842a29af1b8e6c7677f1c86e72fa42) |
| swift/Starscream | [c6bfd1af48ef](https://github.com/daltoniam/Starscream/tree/c6bfd1af48efcc9a9ad203665db12375ba6b145a) |
| swift/swift-asn1 | [9f5426103318](https://github.com/apple/swift-asn1/tree/9f542610331815e29cc3821d3b6f488db8715517) |
| swift/swift-crypto | [bb4ba815dab9](https://github.com/apple/swift-crypto/tree/bb4ba815dab96d4edc1e0b86d7b9acf9ff973a84) |
| swift/ZIPFoundation | [22787ffb59de](https://github.com/weichsel/ZIPFoundation/tree/22787ffb59de99e5dc1fbfe80b19c97a904ad48d) |
| native/libimobiledevice-xcframework | [0f88f7bbd1aa](https://github.com/SideStore/libimobiledevice-xcframework/tree/0f88f7bbd1aa9713d8c8c2255df31f2b25ff9d8a) |
| native/em_proxy | [6e117e140ca7](https://github.com/SideStore/em_proxy/tree/6e117e140ca7cff4ff106bdefa18147552a0e592) |
| native/idevice | [3e55c8486b20](https://github.com/SideStore/idevice/tree/3e55c8486b2057e40c1f74aaaa1155c82341cf76) |
| native/OpenSSL | [fdc9231384f3](https://github.com/krzyzanowskim/OpenSSL/tree/fdc9231384f37f053dffe058fd6dfc6c5072dae5) |
| native/openssl-source | [fe686e15d843](https://github.com/openssl/openssl/tree/fe686e15d84334b284f883118ed92f64b409b3aa) |
| native/libimobiledevice-xcframework/Dependencies/libimobiledevice-glue | [da770a7687f3](https://github.com/libimobiledevice/libimobiledevice-glue/tree/da770a7687f35fbb981db4d7b47b1b032cd5c2c7) |
| native/libimobiledevice-xcframework/Dependencies/libplist | [32428abacb90](https://github.com/libimobiledevice/libplist/tree/32428abacb909988e8e960a8845a6430b17b6a60) |
| native/libimobiledevice-xcframework/Dependencies/libusbmuxd | [93eb168bf6b0](https://github.com/libimobiledevice/libusbmuxd/tree/93eb168bf6b07472d17781328c21df0c60300524) |
