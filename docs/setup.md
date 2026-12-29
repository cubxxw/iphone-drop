# 第一次把直送装到测试机

先在 Mac 上准备 Python 3.9 或更新版本、支持这台 iPhone 的完整 Xcode 和 XcodeGen。iPhone 应用最低部署版本为 iOS 17。真机实测见[设备记录](verification.md)。

## 先看缺什么

在仓库根目录运行 `bin/iphone-drop doctor`。它只读环境和配对信息。没有连接手机也可以先运行 `bin/iphone-drop plan 文件…`，只看文件顺序。

| 检查卡在哪里 | 下一步 |
| --- | --- |
| 找不到 XcodeGen | 已装 Homebrew 时运行 `brew install xcodegen` |
| 找不到 iOS SDK 或 devicectl | 打开完整 Xcode 完成首次启动。有多个版本时，在当前终端用 `export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer` 指向匹配的版本 |
| 没有配对的 iPhone | 用能传数据的 USB 线连接，解锁并信任电脑，在 Xcode 的设备列表确认手机 |
| 连着多台 iPhone | 运行 `xcrun devicectl list devices`，用 `export IPHONE_DROP_DEVICE="指定的设备标识"` 选一台。安装和使用保持同一设置 |
| 没有开启开发者模式 | 在 iPhone 的「设置 → 隐私与安全性」里确认开发者模式，按系统提示操作 |

## 已配对的无线设备

默认只自动选中唯一一台已配对的 USB iPhone。如果 Xcode 已经能无线连接这台测试机，运行 `xcrun devicectl list devices`，找到目标设备的 Identifier，在当前终端设置 `export IPHONE_DROP_DEVICE="设备标识"` 后再执行 `bin/iphone-drop doctor`。预检能看见配对记录，设备是否在线、能否安装仍需实测。初次配对建议用 USB。

请始终使用相同的 Identifier。直送按设备标识保存安装信息和最近批次，换成设备名称或 UDID 时可能找不到之前的记录。`unset IPHONE_DROP_DEVICE` 可恢复默认选机。

## 签名与安装

在 Xcode 的账号设置里登录自己的开发账号。登录 [Apple 开发者账户](https://developer.apple.com/account/) 后，在会员详情里复制十位 [Team ID](https://developer.apple.com/help/glossary/team-id/)。安装脚本使用这个团队签名，允许 Xcode 按需创建开发配置。预检通过不能保证签名可用。

```bash
TEAM_ID=YOURTEAMID ./install.sh
```

把 `YOURTEAMID` 换成自己的编号。使用个人团队且找不到编号时，可在 Xcode 的 Signing & Capabilities 中确认团队，再检查项目 Build Settings 的 Development Team。遇到证书或设备未信任提示，请按 Xcode 和手机提示完成。不要把签名文件或团队编号贴到公开问题中。

## 从 0.1 升级

先保存尚未完成的分享。在仓库根目录用 `git pull --ff-only` 更新源码，保持原来的签名团队和应用标识，重新执行安装脚本。只更新 Mac 命令不会让旧版手机应用支持多选。旧请求没有历史文件，升级后从新传的一批开始验收。

## 换个终端也能用

所有示例均可从仓库根目录用 `bin/iphone-drop` 运行。希望在任意目录用短命令，可在仓库根目录创建一个软链接。已有同名文件时先确认来源。

```bash
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/bin/iphone-drop" "$HOME/.local/bin/iphone-drop"
```

若当前 shell 找不到命令，在对应的 shell 配置中加入 `export PATH="$HOME/.local/bin:$PATH"` 并重开终端。移动仓库后需要更新这个链接。

## 用完之后

`send` 新建一批，`show` 复用旧文件。这两条命令和 `discard` 都会重新启动直送。操作前先处理完手机上打开的分享面板。文件默认留在直送中。用 `iphone-drop discard 批次编号` 清理该批副本，其他应用里的草稿不受影响。签名到期可用同一团队重新运行安装脚本。

[回到首页](../README.md)
