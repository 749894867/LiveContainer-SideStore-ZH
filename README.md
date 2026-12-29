# LiveContainer + SideStore 简体中文社区版

基于 **LiveContainer 3.8.18** 和内置 **SideStore 0.7.0**。这里有中文界面补丁、可审核的本地构建脚本，以及一个只负责续签的 iPhone 快捷指令。

**[让 AI 协助安装](#让-ai-协助安装) · [手动安装与免 JIT](INSTALL.md) · [设置自动续签](SHORTCUTS.md) · [改动与来源](CHANGES.md)**

| 你的情况 | 从这里开始 |
| --- | --- |
| 已经有能手动续签的合并版 | 直接看[自动续签](SHORTCUTS.md)，不用为了快捷指令重装 |
| 有 Mac 和完整 Xcode，想装中文版 | [本地构建](#本地构建)，然后在 iloader 里导入自己生成的 IPA |
| 没有 Mac，或只需要官方版本 | 看 [LiveContainer 官方合并版教程](https://livecontainer.github.io/docs/installation/lc_sidestore)。官方包不含这里的中文改动 |

> 这是独立社区项目。首版提供源码补丁与构建工具，**不提供预编译 IPA**。[依赖说明](CHANGES.md#分发范围)解释了原因。请勿向陌生人发送 Apple 密码、验证码、配对文件或签名证书。

## 让 AI 协助安装

把下面整段复制给有本机终端权限的 Codex 或同类助手。它能先检查工具，再按你的选择构建。登录和安全确认需要本人操作。

```text
请帮我在自己的 iPhone 上安装中文合并版，并配置免 JIT 和 Wi-Fi 自动续签。
项目地址 https://github.com/749894867/LiveContainer-SideStore-ZH
先阅读仓库根目录的 AGENTS.md、INSTALL.md 和 SHORTCUTS.md，说明将要运行的脚本和权限。
先确认是否已经能手动续签。如果能且我只需要快捷指令，直接从快捷指令开始。
否则先只读检查本机条件，核对源码后在独立目录本地构建，逐项验证。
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

`check` 检查环境和文件摘要。`build` 下载固定版本上游源码和依赖，应用补丁，执行离线检查，编译并打包。**无需在构建阶段输入 Apple 账户或接入手机**。成功后，仓库根目录会生成 `LiveContainer+SideStore-3.8.18-zh-Hans-20970-29004-jk-custom.ipa`。接着按[安装步骤](INSTALL.md)用自己的账户签名。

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

在本地连接可用时，曾在锁屏状态下验证「续签所有应用」写入描述文件。也观察到本地隧道未就绪、写入时断开。公开版快捷指令重新生成并通过了签名和动作回读检查，尚未单独完成真机整夜测试，不能保证每天成功。

如需反馈，请提供系统大版本、操作步骤、出错阶段和脱敏错误码。**请勿粘贴原始日志、真机截图、邮箱、设备编号、证书、配对文件、VPN 配置或任何凭据**。

## 开源与致谢

感谢 [LiveContainer](https://github.com/LiveContainer/LiveContainer)、[SideStore](https://github.com/SideStore/SideStore)、[SideSign](https://github.com/SideStore/SideSign)、[iloader](https://github.com/nab138/iloader) 等项目的维护者。本项目使用 AI 辅助整理、开发与验证，未获上游或 Apple 官方背书。许可和具体版本见[改动与来源](CHANGES.md)。
