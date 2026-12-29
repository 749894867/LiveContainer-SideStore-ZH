# 版本、改动与许可

**v3.8.18-zh.3 · 2026-12-29**

独立社区修改。此版本使用 AI 辅助开发、整理和验证。未向上游提交本仓库的改动。

## zh.3 更新

- 详情页的「基本信息」跟随已安装应用的最新记录，显示到期时间与上次续签时间，精确到秒。续签使用主应用对应的描述文件，避免误用扩展的日期。仅更新描述文件时也会保存续签结果。
- 内置 SideStore 新增「设置 → 会话提醒」。续签收到明确的会话过期响应时，可向当前设备发送本地通知。通知不包含账户信息。已送交通知系统的提醒会去重，重新登录成功或主动退出后重置。断网、普通 HTTP 401 和证书失效不触发此提醒。
- 不会自动重新登录，不会定时检查账户。沿用 zh.2 的远程认证选项、许可说明和仅续签的快捷指令。
- 新增 [离线回归测试](tests/test-feature.sh)，覆盖日期来源、重开后的数据读取、错误分类与提醒去重。

## 来源

构建脚本取得以下固定提交并应用补丁，保留原有版权声明。每个补丁的 `diff --git` 文件头列出修改路径。未修改的依赖仍遵循各自上游许可。

| 项目 | 提交 | 本版差异 |
| --- | --- | --- |
| [LiveContainer](https://github.com/LiveContainer/LiveContainer/commit/527ea7ec64b4a2ac9de4016cc7d20969a32e81f1) | `527ea7e` | [Xcode-compat.patch](Xcode-compat.patch) 调整 iOS 27.3 SDK 的锁函数声明，在关于页面增加对应源码与许可链接 |
| [LiveContainer/SideStore](https://github.com/LiveContainer/SideStore/commit/6c257acf15ef95a47759aaf4ff73819d5305d03a) | `6c257ac` | [SideStore.patch](SideStore.patch) 修复续签日期显示，新增会话提醒，汉化界面与提示，调整连接设置、客户端配置、验证缓存和依赖锁文件 |
| [SideSign](https://github.com/SideStore/SideSign/commit/752d1ef602aa792a432ffa1e71646dc1ecf7363c) | `752d1ef` | [SideSign.patch](SideSign.patch) 调整请求头、地址选择、失败处理与本地包依赖 |
| [AnisetteKit](https://github.com/mahee96/AnisetteKit/commit/db8b41022697b6c19be8a5f01a1ce834145a2a26) | `db8b410` | [AnisetteKit.patch](AnisetteKit.patch) 仅编译远程认证所需 Swift 代码，移除原生模拟器依赖 |
| [minimuxer](https://github.com/SideStore/minimuxer/commit/f7799c48a95a09ec4c94a8df58b0a55e0d8bb2bb) | `f7799c4` | 未修改 |
| [litehook](https://github.com/LiveContainer/litehook/commit/a7e9f599d7f0b3d77008ad62bf10cb10dab6eca9) | `a7e9f59` | 未修改 |
| [dylibify](https://github.com/LiveContainer/dylibify/commit/5daf713df9fb07724510490c88aa8e00061be14a) | `5daf713` | 本地打包工具，未修改 |

## 登录和网络边界

- `-20970` 相关改动仅在开始与完成登录时声明 SideStore 的名称和应用标识。参考 [SideSign 的相关提案](https://github.com/SideStore/SideSign/pull/15)。
- `-29004` 相关改动参考 [iloader v2.4.7](https://github.com/nab138/iloader/releases/tag/v2.4.7) 与 [isideload](https://github.com/nab138/isideload/commit/629759e29850991b7af3874f7d3ea26a006b0b4f)。在 Swift 中统一登录请求头、请求正文和双重认证中的客户端字段，保留有效手动值。不内置第三方修复包。不能保证 Apple 接受登录。
- 两个 SideStore 地址沿用原有 ADI 缓存。jkcoxson 和每个自定义地址使用按来源隔离的缓存。切换服务时可能需要重新验证。未增加批量登录重试或自动撤销证书功能。
- 内置 Anisette 客户端关闭自动换站、外部目录、设备端认证和 HTTP 重定向。选站范围只影响 Anisette 请求。Apple 登录、开发者服务、软件源和其他应用各自联网。
- 自定义地址使用可信 TLS 证书的 HTTPS 根地址，允许端口。例如 `https://your-host.example:6969`。不填账户、密码、路径、查询参数或片段。服务需支持 V3 和首次握手的 WebSocket。保存只检查格式，点选并看到勾号才会启用。要编辑或删除当前地址，先选择其他内置地址。删除地址不会清除所有钥匙串数据。

## 验证记录

初始构建环境为 Apple 芯片 Mac、Xcode 27.3、iOS 27.3 SDK 和 ldid 2.1.5。其他版本的工具链尚未全面验证。

- 重新检出七个上游固定提交后，四个补丁可干净应用，重新生成的差异与补丁一致。
- `check-local.py` 提取实际源码片段，使用离线样例检查请求字段、服务选择、输入校验、缓存隔离和重定向处理。不会提交真实登录。
- `bash tests/test-feature.sh` 在已打补丁的目录中从 Swift 代码提取日期逻辑，验证主描述文件选择、续签日期更新和重开后的读取。会话测试检查 6 个过期示例、16 个不应触发的示例、去重和重新登录后的状态重置。
- `check-zh.py` 检查本地 IPA 的版本、编译后的中文字符串、界面资源和服务器名称。静态检查不能验证账户可用性。
- 快捷指令模板从零生成。签名后已回读核对动作。仅检查 Wi-Fi 并请求 LiveContainer 续签，没有 VPN 操作和导入问题。定时需在每部手机上单独创建。

## 分发范围

zh.1 只发布补丁。zh.2 从 AnisetteKit 构建目标中去掉 Unicorn 和原生模拟器核心，禁用本地提供方，保留远程 Anisette。构建日志和新 SideStore 二进制均通过排除检查。除用户主动点开的源码链接外，未为许可说明增加网络访问。没有变更自动续签快捷指令。

同一版本发布页提供未使用个人开发者证书的 IPA、对应源码包及许可说明。详细目录见 [SOURCES.md](SOURCES.md)，许可文本见 [ThirdPartyNotices.txt](ThirdPartyNotices.txt)。本次只做了编译及离线验证，未测试新包的真机登录与续签。

## 许可

LiveContainer、SideStore 和 AnisetteKit 的改动、本项目新增的脚本、说明与通用模板按 [AGPL v3](LICENSE) 分发。`SideSign.patch` 按 [SideSign 上游声明](https://github.com/SideStore/SideSign/blob/752d1ef602aa792a432ffa1e71646dc1ecf7363c/README.md#license)适用 [GPL v3](LICENSE-GPL-3.0)。各上游商标、版权和依赖许可归相应权利人所有。
