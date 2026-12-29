# LiveContainer + SideStore 简体中文社区版

基于 **LiveContainer 3.8.18** 和内置 **SideStore 0.7.0**。下载中文 IPA 后即可用自己的账户签名安装。自动续签快捷指令不会切换 VPN。

**[下载中文 IPA · 3.8.18-zh.3](https://github.com/749894867/LiveContainer-SideStore-ZH/releases/download/v3.8.18-zh.3/LiveContainer-SideStore-3.8.18-zh.3.ipa)**　[发布页与配套源码](https://github.com/749894867/LiveContainer-SideStore-ZH/releases/tag/v3.8.18-zh.3)　[校验与安装](INSTALL.md)

用 iloader 选择「导入 IPA」，无需自行编译。文件使用临时签名，仍需你自己的开发者身份。

## zh.3 更新

- **续签后看新日期**。在内置 SideStore 的「我的应用」长按 LiveContainer，打开「详细信息 → 基本信息」，可查看最新记录的到期时间和上次续签时间。安装包内的原始日期单独显示。
- **会话过期时提醒你手动登录**。在「设置 → 会话提醒」点「发送测试通知」，按提示允许 LiveContainer 发送通知。续签时收到明确的会话过期响应才会提醒，同一次过期只提醒一次。不会自动登录或定时探测账户。

本版 IPA 的 SHA-256（自签前）

```text
f04c832b439efb4b53526de0634d1c0041d65b6c1d01444d16838468345b6ebd
```

**[让 AI 协助安装](#让-ai-协助安装) · [手动安装与免 JIT](INSTALL.md) · [设置自动续签](SHORTCUTS.md) · [改动与来源](CHANGES.md)**

| 你的情况 | 从这里开始 |
| --- | --- |
| 已经有能手动续签的合并版 | 直接看[自动续签](SHORTCUTS.md)，不用为了快捷指令重装 |
| 想自己编译、有完整 Xcode | [本地构建](#本地构建)，然后在 iloader 里导入自己生成的 IPA |
| 只需要官方版本 | 看 [LiveContainer 官方合并版教程](https://livecontainer.github.io/docs/installation/lc_sidestore)。官方包不含这里的中文改动 |

> 这是独立社区项目。本次发布提供[对应源码](SOURCES.md)和[第三方许可](ThirdPartyNotices.txt)。请勿向陌生人发送 Apple 密码、验证码、配对文件或签名证书。

## 让 AI 协助安装

把下面整段复制给有本机终端权限的 Codex 或同类助手。它能先检查工具，再协助下载校验或从源码构建。登录和安全确认需要本人操作。

```text
请帮我在自己的 iPhone 上安装中文合并版，并配置免 JIT 和 Wi-Fi 自动续签。
项目地址 https://github.com/749894867/LiveContainer-SideStore-ZH
先阅读仓库根目录的 AGENTS.md、INSTALL.md 和 SHORTCUTS.md，说明将要运行的脚本和权限。
先确认是否已经能手动续签。如果能且我只需要快捷指令，直接从快捷指令开始。
否则优先下载本仓库 v3.8.18-zh.3 的 IPA，核对 SHA-256 后用 iloader 导入，不需要重复编译。
安装、覆盖、系统信任和自动化先征得我同意。只设置续签，不更改我的 VPN。登录与验证由我本人操作。
不要撤销证书、卸载旧版、上传私密文件或反复尝试登录。最后告诉我哪些步骤已经实际验证。
```

也可以直接查看 [AI 操作指引](AGENTS.md)。只有聊天能力的助手可以逐步讲解，无法直接操作设备。

## 这个版本改了什么

- 内置 SideStore 的登录、证书、配对、健康检查和续签界面使用简体中文。部分原始错误和系统对话框保留原文。
- 针对 `-20970` 和 `-29004` 调整登录请求的一致性。账户限制、网络异常仍可能导致登录失败。
- 登录与续签使用你选中的一台 Anisette 服务器，关闭自动轮换。默认选择 `ani.sidestore.io`，可改选 `new.ani.sidestore.io`、第三方 `mac-ani.jkcoxson.com` 或自行配置的 HTTPS 根地址。第三方服务可收到设备标识和认证数据。
- 快捷指令在有 Wi-Fi 时调用「续签所有应用」，不会切换、连接或断开 VPN。**个人定时自动化需要在每部手机上创建**，导入文件不会直接改变定时或网络设置。

## 本地构建

先安装完整 Xcode、iOS SDK、Git、Python 3.9+ 和 `ldid`。在 Mac 终端使用新的目录。执行前先阅读脚本。

```sh
git clone https://github.com/749894867/LiveContainer-SideStore-ZH.git
cd LiveContainer-SideStore-ZH
bash quick-start.sh check
bash quick-start.sh build
```

`check` 检查环境和文件摘要。`build` 下载固定版本上游源码和依赖，应用补丁，执行离线检查，编译并打包。**无需在构建阶段输入 Apple 账户或接入手机**。成功后，仓库根目录会生成 `LiveContainer-SideStore-3.8.18-zh.3.ipa`。已完成源码检出和补丁应用时，还可在仓库根目录运行 `bash tests/test-feature.sh`，离线检查日期更新和会话提醒逻辑。接着按[安装步骤](INSTALL.md)用自己的账户签名。

## 快捷指令下载

- [WiFi-Refresh.shortcut](https://github.com/749894867/LiveContainer-SideStore-ZH/raw/refs/heads/main/WiFi-Refresh.shortcut)

**只续签，保持你的网络设置不变。** 请先确认内置 SideStore 可以手动续签。若续签依赖本地隧道，请自己确保它在定时触发时可用。阅读[导入和定时步骤](SHORTCUTS.md)，或查看[生成代码](make_shortcuts.py)。只需一条个人自动化。

仅需续签时，把下面这段复制给 AI 即可。

```text
请阅读 https://github.com/749894867/LiveContainer-SideStore-ZH/blob/main/SHORTCUTS.md
我已有合并版，只帮我检查能否手动续签，然后协助导入 WiFi-Refresh 并按我选定的时间设置每日运行。
只调用 LiveContainer 的续签所有应用，不要切换 VPN、重装应用、替换证书或增加恢复任务。
```

## 验证范围和反馈

zh.3 公开包通过了编译、离线回归和包结构检查。开发版在真机上验证过续签后日期更新、重开后显示以及锁屏测试通知。这个公开包尚未单独做真机安装和续签测试，真实会话过期时的通知投递也未实测。锁屏续签依赖系统调度、配对、网络和账户状态，请定期核对续签记录。

如需反馈，请提供系统大版本、操作步骤、出错阶段和脱敏错误码。**请勿粘贴原始日志、真机截图、邮箱、设备编号、证书、配对文件、VPN 配置或任何凭据**。

## 开源与致谢

感谢 [LiveContainer](https://github.com/LiveContainer/LiveContainer)、[SideStore](https://github.com/SideStore/SideStore)、[SideSign](https://github.com/SideStore/SideSign)、[iloader](https://github.com/nab138/iloader) 等项目的维护者。本项目使用 AI 辅助整理、开发与验证，未获上游或 Apple 官方背书。许可和具体版本见[改动与来源](CHANGES.md)。
