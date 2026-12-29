# Wi-Fi 自动续签

[返回首页](README.md) · [安装与免 JIT](INSTALL.md)

**[下载 WiFi-Refresh.shortcut](https://github.com/749894867/LiveContainer-SideStore-ZH/raw/refs/heads/main/WiFi-Refresh.shortcut)** · [检查生成代码](make_shortcuts.py)

这个快捷指令只做一件事。有 Wi-Fi 时，调用 LiveContainer 的「续签所有应用」。**不会连接、切换或断开 VPN**，也没有额外的 VPN 恢复任务。

> 先在内置 SideStore 中手动续签成功。快捷指令不会替你建立本地连接。如果你的设置依赖某条隧道，请自行确保它在计划时间可用。连上普通 Wi-Fi 不一定能完成续签。

## 1. 在 iPhone 上导入

1. 使用 Safari 下载上方的文件。若未自动打开，在「文件」中点开 `WiFi-Refresh.shortcut`。查看动作后再点「添加快捷指令」。不需要填写账户、VPN 名称或订阅地址。
2. 进入「快捷指令」编辑器，核对下面的动作。不同系统版本的中文名称可能略有差异。

```text
获取网络详细信息 → Wi-Fi → 网络名称
如果「网络名称」有任何值
    LiveContainer → 续签所有应用（关闭运行时显示）
结束如果
```

3. 由于自签工具可能改写应用标识，如果显示「未知操作」或找不到应用，先打开一次自己的 LiveContainer 及内置 SideStore，再在条件内手动添加本机的「续签所有应用」替换失效动作。导入失败时也可以照上方四行手工创建。
4. 在 Wi-Fi 连接下先解锁运行一次，按系统提示自行决定是否授权访问网络名称。名称只用于本机条件判断，不写入文件或上传。没有权限、未联网或读不到名称时，指令可能跳过续签。
5. 到内置 SideStore 的「设置 → 查看续签记录」核对新记录的时间和状态。只有「快捷指令运行完成」提示无法证明续签成功。

## 2. 每天自动执行

在 iPhone「快捷指令 → 自动化」中新建「特定时间」个人自动化，选择每天适合你的时间，例如 **03:00**。选择「立即运行」，指定 **WiFi-Refresh**。不同 iOS 版本可能显示为「运行快捷指令」再选择名称。

- 只需要这一条定时任务。导入文件不会自动创建日程。
- 如需锁屏执行，在系统提供该选项时允许锁定时运行。手机重启后先解锁一次。
- 若要实测，可将时间临时设为几分钟后，锁屏并退出 iPhone 镜像。稍后核对对应时间的成功记录，再把时间调回日常计划。
- 如果你曾使用其他带 VPN 的自动化，请自行检查原来的动作。导入新模板不会修改或停用旧日程。
- 想暂停时，在「自动化」里关闭这条定时任务即可。

## 3. 没有续签成功时

| 现象 | 建议 |
| --- | --- |
| 提示会话已过期 | 在内置 SideStore 用原自签账户亲自登录，然后手动续签确认。无需删除证书或快捷指令 |
| 没有新的续签记录 | 检查定时是否启用、Wi-Fi 名称是否有值、本机的续签动作能否识别 |
| 手动成功，锁屏失败 | 检查重启后是否解锁过、快捷指令运行权限以及定时触发时本地连接是否可用 |
| `DeviceEndpointNotInitialized` | 检查 SideStore 健康检查、本机配对和隧道状态，参见 [SideStore #1839](https://github.com/SideStore/SideStore/issues/1839) |
| `InvalidVPN` 或 `UnexpectedEof` | 写入描述文件时连接可能中断。检查网络并手动验证，参见 [SideStore #1714](https://github.com/SideStore/SideStore/issues/1714) |

zh.3 可在内置 SideStore 的「设置 → 会话提醒」测试本地通知。无需重新导入快捷指令。它只在续签收到明确的会话过期响应时提醒，不会自动登录。核对日期请看「我的应用 → 长按应用 → 详细信息 → 基本信息」。

请在到期前留出手动续签时间。公开模板通过了 Apple 的文件签名和动作回读检查，尚未在其他设备上完成整夜测试。

## 4. 自己生成文件

```sh
python3 make_shortcuts.py --out generated
```

仅生成可读的 plist，不读取你的系统快捷指令库。在 Mac 上执行 `python3 make_shortcuts.py --out generated --sign` 可生成可导入的文件。按 [Apple 的说明](https://support.apple.com/guide/shortcuts-mac/apd455c82f02/mac)，签名时 Apple 会接收模板副本进行验证。不要往模板写入私密配置。
