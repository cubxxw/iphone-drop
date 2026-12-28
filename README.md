# 直送 · iPhone Drop

**从 Mac 把一组原图送到测试 iPhone。想分享第 7 张，直接用 `iphone-drop show 7`。**

[![直送真机演示。12 张图传入 iPhone，选出第 7 张，用 iPhone-use 在小红书保存两篇测试草稿](media/demo.gif)](https://github.com/cubxxw/iphone-drop/releases/download/v0.1.0/iphone-drop.mp4)

[高清演示 · 22 秒](https://github.com/cubxxw/iphone-drop/releases/download/v0.1.0/iphone-drop.mp4)　·　[下载源码](https://github.com/cubxxw/iphone-drop/releases/tag/v0.1.0)　·　[接入 Agent](docs/agents.md)　·　[真机记录](docs/verification.md)

以前我让 Agent 往 iPhone 送图，它会在 Mac 上起一个临时网页，把图片打成压缩包，再用 Safari 下载、解压、找文件。后来我发现，测试机已经能连上 Xcode，完全可以把图片直接写进自己的 App。

直送由一个命令行工具和一个很小的 iPhone 应用组成。文件走 Xcode 的开发设备通道，手机上弹出系统分享面板。无须中转服务器，也不用先把测试图存进相册。

## 第一次使用

准备一台 Mac 和一台可以做开发测试的 iPhone。需要 Python 3.9 以上、支持这台手机的完整 Xcode 和 XcodeGen。项目的最低部署版本为 iOS 17，实测版本见[设备记录](docs/verification.md)。

1. 在 Xcode 中登录开发账号。用 USB 连接已解锁的 iPhone，信任电脑，开启开发者模式。先确认 Xcode 能识别这台真机。
2. 复制开发团队的十位编号，替换下面的 `YOURTEAMID`。安装脚本会用你的账号签名并安装直送，必要时由 Xcode 创建开发配置。
3. 在 Mac 终端运行以下命令。已安装 XcodeGen 可跳过第一行。

```bash
brew install xcodegen
git clone https://github.com/cubxxw/iphone-drop.git
cd iphone-drop
TEAM_ID=YOURTEAMID ./install.sh
export PATH="$PWD/bin:$PATH"
```

如果只想先看效果，仓库里有一组用 Swift 绘制的编号测试卡。

```bash
swift demo/cards.swift
iphone-drop send --show list cards/*.png
iphone-drop show 7
```

手机会先列出 12 张图。第二条直送命令选中橙色的「07 日落」并打开分享面板。此时可以自己选应用，也可以让已授权的手机 Agent 接手。

## 一组素材，两种用法

| 要做的事 | 命令 |
| --- | --- |
| 传入素材并打开整组分享 | `iphone-drop send 01.png 02.png 03.png` |
| 只传文件，稍后再选 | `iphone-drop send --show list cards/*.png` |
| 再次分享第 7 张或整组 | `iphone-drop show 7` 或 `iphone-drop show all` |
| 传一段视频并读回校验 | `iphone-drop send --verify clip.mp4` |
| 查询手机最近一次回执 | `iphone-drop --json status` |
| 找回旧批次里的第 2 项 | `iphone-drop show 2 --batch 批次编号` |
| 清除这批文件在直送里的副本 | `iphone-drop discard 批次编号` |

`send` 每次新建一批，`show` 复用已传的文件。直送负责交出文件，[iPhone-use](https://github.com/zhongerxin/iPhone-use) 负责选择小红书、填文案和存草稿。测试时我重开了两篇草稿，一篇是第 7 张，另一篇从 01 排到 12。没有发布笔记。

## 使用前值得知道的事

- 文件按命令参数顺序编号，副本使用 `0001.png` 这样的文件名。请先确定通配符展开顺序。校验比对文件内容，目标应用接收后可能会再压缩。
- 直送接收 PNG、JPEG、HEIC、GIF、MOV、MP4 和 PDF。分享面板列出哪些应用，由系统和接收方决定。只支持相册选图的场景仍需要导入相册。
- 再次调用 `send` 或 `show` 会重启直送。先确认上一次分享是否结束。批次保留在手机上，使用完毕可按编号清理。直送不会清理其他应用的草稿。
- 多台设备同时连接时，先通过 `xcrun devicectl list devices` 确认目标，再设置 `IPHONE_DROP_DEVICE`。安装和使用时保持相同的设备选择。签名到期可用同一个团队重新安装。
- 命令行不依赖 iPhone-use，也不要求启动 WebDriverAgent。配对和解锁仍需按 iOS 提示操作。

[命令行源码](bin/iphone-drop) · [iPhone 端源码](ios/Sources/DirectDrop.swift) · [提交问题](https://github.com/cubxxw/iphone-drop/issues) · [MIT 许可证](LICENSE)
