# iPhone 上的 Wi-Fi 自动续签

[返回首页](README.md) · [安装与免 JIT](INSTALL.md)

**先手动续签成功一次。** 确认 Wi-Fi、配对和本地续签隧道都正常，再开始配置。下列流程使用 LiveContainer 合并版提供的「续签所有应用」动作。它会处理内置 SideStore 管理的应用，不会为你换证书。

## 1. 下载并检查动作

| 模板 | 用途 | 下载 |
| --- | --- | --- |
| WiFi-Refresh | 有 Wi-Fi 时切换隧道，等待 5 秒，续签后恢复日常 VPN | [下载主指令](https://github.com/749894867/LiveContainer-SideStore-ZH/raw/refs/heads/main/WiFi-Refresh.shortcut) |
| Restore-VPN | 如果续签中途停止，独立切回日常 VPN | [下载可选的恢复指令](https://github.com/749894867/LiveContainer-SideStore-ZH/raw/refs/heads/main/Restore-VPN.shortcut) |

使用 iPhone 的 Safari 下载，若未自动打开，可在「文件」中点开 `.shortcut`，检查后添加。两份文件由[开源脚本](make_shortcuts.py)从空白生成。它们不含你或他人的 VPN 地址、设备标识和 Apple 登录信息。

- 第一处 VPN 选择专用于 SideStore 的本地隧道，例如 WireGuard 里的 SideStore。
- 第二处 VPN 选择平时使用的配置。**没有日常 VPN** 时，把最后一个「连接 VPN」改成「断开续签用的 VPN」，跳过独立恢复指令即可。若导入强制要求选择，可先选择续签隧道，在首次执行前改为断开。
- 导入后进入编辑器核对两个 VPN 动作。如果显示空值、红字或「未知操作」，手动重新选择。不同签名工具可能更改应用标识。此时删除失效的续签动作，在同一位置重新添加本机 **LiveContainer → 续签所有应用**，关闭「运行时显示」。不用打开 App、模拟点击或填写密码。
- 需要独立恢复时，在 Restore-VPN 中选择同一个日常 VPN。这个动作**每次都会连接指定的 VPN**，即使未连 Wi-Fi、续签已成功、你当时手动选择了其他 VPN。接受这种行为后再设定时。

## 2. 手动创建或核对

若系统无法识别模板，按顺序手动添加下面的动作即可。名称随系统版本和语言略有不同。

```text
获取网络详细信息 → Wi-Fi → 网络名称
如果「网络名称」有任何值
    设置 VPN → 连接 → 续签专用隧道
    等待 5 秒
    LiveContainer → 续签所有应用（关闭运行时显示）
    设置 VPN → 连接 → 日常 VPN
结束如果
```

Wi-Fi 名称只用于本机判断。没有权限读取名称时，主指令可能直接跳过。若不用日常 VPN，按上节修改最后一个动作。可选的独立恢复指令只需要「设置 VPN → 连接 → 日常 VPN」。

先在解锁状态手动运行，完成必要的权限确认。去「SideStore → 设置 → 查看续签记录」检查本次记录，再到系统 VPN 页面确认已恢复。**遇到错误时，后续恢复动作可能被跳过。**

## 3. 设置每天运行

1. 在 iPhone 打开「快捷指令 → 自动化」，新建「特定时间」个人自动化。示例为每天 **03:00**，选择「立即运行」和 WiFi-Refresh。
2. 检查快捷指令详情中的锁屏运行权限。系统版本支持时允许锁定时运行。若手机刚重启，先解锁一次。保持 Wi-Fi 连接。
3. 可选地新建第二条个人自动化，在每天 **03:02** 运行 Restore-VPN。如果该网络续签通常超过两分钟，应延后恢复时间，避免打断写入。
4. 实测时先临时改为几分钟后，锁屏并退出 iPhone 镜像。稍后查看新续签记录和 VPN 状态。核对后把测试时间改回日常时间。**导入模板不会自动创建或打开这两条个人自动化。**

## 4. 遇到失败

- 先恢复原网络。若锁屏时一直提示隧道不可达，回到 LiveContainer 主页，重新启动内置 SideStore，检查配对与隧道后再手动运行。参见 [SideStore #1839](https://github.com/SideStore/SideStore/issues/1839)。
- 若写入描述文件时连接断开，保留证书，检查隧道和 [SideStore #1714](https://github.com/SideStore/SideStore/issues/1714)。登录阶段和安装阶段分别排查。
- 已验证过按此顺序手工设置的锁屏流程，也遇到过失败。Apple 的模板签名并不能验证某一部 iPhone 的 VPN 绑定或锁屏执行。到期前留出手动续签时间。
- 想停止自动化时，在「自动化」中关闭两条相应的定时任务，确认网络已恢复即可。

## 自己生成模板

```sh
python3 make_shortcuts.py --out generated
```

这一步只生成可读的 plist，不读取系统快捷指令库。要在 Mac 上生成可供他人导入的文件，可使用 `python3 make_shortcuts.py --out generated --sign`。按 [Apple 的说明](https://support.apple.com/guide/shortcuts-mac/apd455c82f02/mac)，签名时 Apple 会接收模板副本进行验证。不要往模板写入私密配置。
