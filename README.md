# 直送 · iPhone Drop

把 Mac 上的图片、视频或 PDF 送到测试 iPhone，直接打开系统分享面板。整组只传一次，之后按编号选第 7 张。

```bash
iphone-drop send --show list cards/*.png
iphone-drop show 7
```

## 接上第一台手机

需要 Mac、支持该手机系统的 Xcode、Python 3.9 以上、XcodeGen 和一台启用开发者模式的 iPhone（iOS 17 起）。先在 Xcode 登录开发账号，用 USB 连上已解锁且信任这台 Mac 的测试机。

```bash
git clone https://github.com/cubxxw/iphone-drop.git
cd iphone-drop
brew install xcodegen
TEAM_ID=你的十位开发团队编号 ./install.sh
export PATH="$PWD/bin:$PATH"
swift demo/cards.swift
iphone-drop send --show list cards/*.png
iphone-drop show 7
```

手机上的直送由你签名。传输使用 Xcode 的开发设备通道，无须在 Mac 开网页或给直送相册权限。文件保留在直送自己的目录，按输入顺序编号。使用 `iphone-drop discard 批次编号` 清理副本。

`presented` 只代表系统面板打开。选择应用、保存草稿、最终发布分别由人或获授权的 Agent 完成。

[MIT 许可证](LICENSE)
