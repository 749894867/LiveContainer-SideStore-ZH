# 下载、自签安装与首次续签

[返回首页](README.md) · [快捷指令](SHORTCUTS.md) · [AI 操作指引](AGENTS.md)

已有可正常手动续签的合并版时，可以直接使用快捷指令。安装前先备份重要应用数据，并保留能正常使用的旧版 IPA。使用不同开发者身份可能导致无法覆盖，或失去原有应用组和钥匙串数据的访问权限。

## 一、获取中文 IPA

**[下载 LiveContainer-SideStore-3.8.18-zh.3.ipa](https://github.com/749894867/LiveContainer-SideStore-ZH/releases/download/v3.8.18-zh.3/LiveContainer-SideStore-3.8.18-zh.3.ipa)** · [发布页、校验值和源码](https://github.com/749894867/LiveContainer-SideStore-ZH/releases/tag/v3.8.18-zh.3)

下载后先核对 SHA-256。请在文件所在目录执行符合你系统的命令。确认与下面的值相符后直接跳到第二节。文件需要自行签名，不需要把账户或证书发给项目作者。

```text
f04c832b439efb4b53526de0634d1c0041d65b6c1d01444d16838468345b6ebd
```

macOS

```sh
shasum -a 256 LiveContainer-SideStore-3.8.18-zh.3.ipa
```

Windows PowerShell

```powershell
Get-FileHash -Algorithm SHA256 -Path .\LiveContainer-SideStore-3.8.18-zh.3.ipa
```

核对的是下载时的原文件。自行签名后摘要会改变。若原文件摘要不匹配，请不要安装。此版本移除了未启用的本地认证模拟器，只支持远程 Anisette。公开包已执行离线验证，尚未做此包的真机登录和续签测试。

### 可选 · 自行构建

需要 macOS、完整 Xcode 和 iOS SDK、Git、Python 3.9+、`ldid`。在 Xcode 中完成第一次启动和所需组件安装。构建脚本默认使用 `/Applications/Xcode.app`。可在当前终端通过 `DEVELOPER_DIR` 指定其他 Xcode，不必更改系统设置。

```sh
git clone https://github.com/749894867/LiveContainer-SideStore-ZH.git
cd LiveContainer-SideStore-ZH
bash quick-start.sh check
bash quick-start.sh build
```

- `check` 只做本机检查。缺少工具时先解决提示的第一项。`ldid` 用于打包阶段的临时签名，需加入 `PATH`，参考 [ProcursusTeam/ldid](https://github.com/ProcursusTeam/ldid)。
- `build` 需联网拉取上游源码和固定依赖。它会运行 `bash build-local.sh checkout` 和 `bash build-local.sh`。首次检出只执行一次。构建失败时可以在本机检查 `logs/` 内的错误，勿将完整日志发到公共平台。
- 已完整检出但编译中断时，修好依赖后运行 `bash build-local.sh`，然后 `python3 check-zh.py`。如果文件已被修改，先保存自己的工作，再用新目录重建。
- 成功后生成 `LiveContainer-SideStore-3.8.18-zh.3.ipa`。文件仍需使用你自己的开发者身份签名。编译器、SDK 和时间信息可能使重建后的摘要不同。

## 二、用 iloader 安装自己的 IPA

对照 [LiveContainer 合并版安装说明](https://livecontainer.github.io/docs/installation/lc_sidestore)和 [iloader 官方发布页](https://github.com/nab138/iloader/releases/latest)。

1. 使用 USB 连接已解锁的 iPhone，确认这是自己信任的电脑。在 iloader 中核对目标设备。
2. 亲自在 iloader 内登录用于自签的 Apple 账户并完成双重认证。保留旧版数据时尽量沿用原签名身份。App Store 的商店账户与自签账户可能不同。
3. **选择「导入 IPA」并选中下载并校验过的文件或自行构建的文件**。预置的合并版安装按钮会下载原版，见 [iloader 的选择逻辑](https://github.com/nab138/iloader/blob/v2.4.8/src/App.tsx#L348-L395)。如需撤销已有证书、卸载或切换团队，先停下来核对。
4. 配对若未自动完成，在 iloader 的配对管理里核对目标设备和 LiveContainer，按提示仅为这一个应用导入。配对文件属于敏感数据。
5. 根据 iOS 提示，在「设置 → 通用 → VPN 与设备管理」核对并信任自己的开发者。在需要时进入「隐私与安全性 → 开发者模式」，按系统提示重启、解锁和确认。开发者模式会降低部分系统保护，只在理解风险后开启。
6. 打开 LiveContainer，核对版本、左上角内置 SideStore 入口和中文界面。此社区版与同签名身份的旧版可能共享应用数据和免 JIT 私钥，请先审查来源。

## 三、手动续签

参考 [SideStore 前置条件](https://docs.sidestore.io/docs/installation/prerequisites)和[安装页面](https://docs.sidestore.io/docs/installation/install)。下列流程以 WireGuard 为例。

1. 连接 Wi-Fi，记住当前 VPN 状态。若还没有续签用的本地隧道，从官方指引配置。不要导入他人的私人 VPN 文件。
2. 在 LiveContainer 的 App 页面进入内置 SideStore。检查配对和本地网络权限。使用 WireGuard 时，在连接设置中确认「EMProxy (WireGuard) 服务器」已打开，按提示重启应用，再接通 SideStore 隧道。其他连接方式按相应官方说明操作。
3. 查看「健康检查」。在「设置 → Anisette 认证服务器」确认选中的地址。内置默认是 `https://ani.sidestore.io`。可手动改选 `https://new.ani.sidestore.io`。只有在信任运营方时才选第三方或自定义服务。该选项与电脑 iloader 的设置相互独立。
4. 在手机端用与签名相同的账户亲自登录。确认「我的应用」列表后，执行一次「全部续签」。它可能处理列表中的多个应用。进入「设置 → 查看续签记录」，核对本次执行时间和结果。
5. 恢复日常 VPN 或断开临时隧道。若中途失败，也要检查网络是否恢复。

## 四、免 JIT

退出内置 SideStore，回到 LiveContainer 的设置。先运行[免 JIT 诊断](https://livecontainer.github.io/docs/faq/jit-less-mode-setup)。已有可用证书时保留即可。如需初始化，按提示从内置 SideStore 导入自己的证书，再次诊断并做签名测试。不要向陌生人索取或分享 P12、证书口令和描述文件。免 JIT 不能保证所有容器应用都能运行。

## 五、核对到期时间和会话提醒

1. 在内置 SideStore 的「我的应用」长按 LiveContainer，进入「详细信息 → 基本信息」。续签后对照「上次续签时间」「到期时间」和续签记录。当天多次续签时，剩余天数可能不变。「安装包内的原始描述文件」保留安装时的日期。
2. 打开内置 SideStore 的「设置 → 会话提醒 → 发送测试通知」。如有提示，允许 LiveContainer 发送通知，然后锁屏，约 6 秒后查看通知中心。测试无需登录或续签。
3. 续签时如果 Apple 明确返回会话已过期，应用会尝试发送本地提醒。成功提交通知后，同一次过期不重复提醒。它不会预先检测过期时间，也不会自动登录。请亲自在内置 SideStore 用原自签账户重新登录，再手动续签确认。保留现有证书，不用退出系统 Apple 账户。

## 常见问题

| 现象 | 优先检查 |
| --- | --- |
| 登录出现 `-20970`、`-29004` | 确认账号状态、时间、所选 Anisette 服务和客户端配置。此版本只调整兼容性。不要连续提交密码或验证码 |
| TLS 超时、HTTP 503 | 暂停登录。检查当前网络和服务状态。首页能打开不代表认证接口或 WebSocket 可用 |
| 健康检查报 Ping、配对或 `DeviceEndpointNotInitialized` | 核对 Wi-Fi、WireGuard 隧道、EMProxy 和配对对应关系。先重启应用再测，避免直接重置配对 |
| `InvalidVPN`、`UnexpectedEof` | 可能在写入描述文件时本地连接中断。先检查网络，再查看新续签记录。不要只凭获取到描述文件就判定成功 |
| 详情日期没有更新 | 确认已安装 zh.3，核对「基本信息」和本次续签记录是否成功。若仍不一致，请按较早的到期时间预留处理时间 |
| 收不到会话提醒 | 先发测试通知，检查 iOS「设置 → 通知 → LiveContainer」、专注模式和通知中心。网络中断、普通 401 或证书过期不会触发此提醒 |
| 提示撤销证书 | 停下并确认同账户下是否还有其他应用在使用它。不要把撤销证书当成通用修复 |

手动续签通过后，再按[自动化指南](SHORTCUTS.md)设置定时。
