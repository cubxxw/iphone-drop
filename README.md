# 直送 · iPhone Drop

**把 12 张图送到测试 iPhone。想单独分享第 7 张，不用再传一遍。**

我让 Agent 帮忙存小红书草稿时，它在 Mac 上起了个网页，把图压成包，再去手机上打开 Safari 下载、解压。传完还得一张张找。有次我看着它滑到下一张，预览里却还是上一张。

后来我给测试机装了个小应用。现在从 Mac 发两条命令，就能在手机上看到第 7 张的分享面板。

```bash
iphone-drop send --show list cards/*.png
iphone-drop show 7
```

我用同一组测试图存了两篇草稿。一篇只放橙色的「07 日落」，另一篇从 01 排到 12。重开都对得上。直送负责把文件交给系统分享面板，后面选小红书、写文案和存稿用的是 [iPhone-use](https://github.com/zhongerxin/iPhone-use)。

[![从 Mac 终端到 iPhone 分享面板，再到小红书草稿箱](media/demo.gif)](https://github.com/cubxxw/iphone-drop/releases/download/v0.1.0/iphone-drop.mp4)

[横屏实录 · 22 秒](https://github.com/cubxxw/iphone-drop/releases/download/v0.1.0/iphone-drop.mp4) · [手机看竖版](https://github.com/cubxxw/iphone-drop/releases/download/v0.1.0/iphone-drop-x.mp4) · [真机记录](docs/verification.md) · [接入 Agent](docs/agents.md)

## 值得装吗？

如果你经常用同一台测试机检查分享流程，或者让 Agent 按顺序挑图，直送可以省掉反复找图的步骤。它需要 Mac、USB 连接和一台能用 Xcode 签名安装应用的 iPhone。无需中转服务器或照片权限。

偶尔给自己发一张图，我会直接用隔空投送。要测相册选图，请先把素材导入照片图库。直送走的是系统分享面板。

## 不接手机，先看第 7 张是哪张

```bash
git clone https://github.com/cubxxw/iphone-drop.git
cd iphone-drop
swift demo/cards.swift
bin/iphone-drop plan cards/*.png
```

在 Mac 上运行。脚本会新建 `cards` 目录，生成 12 张编号卡。目录已存在时会停下，避免覆盖原图。可以直接复用已生成的测试卡，或给脚本传一个新目录名。`plan` 只读本地文件，输出中第 7 项应为 `07.png`。

## 接上测试机

需要 Python 3.9+、完整 Xcode、XcodeGen 和已启用开发者模式的 iPhone。用 USB 连接，解锁并信任这台 Mac。在 Xcode 登录开发账号，把 `YOURTEAMID` 换成自己的十位 [Team ID](https://developer.apple.com/help/glossary/team-id/)。

```bash
bin/iphone-drop doctor
TEAM_ID=YOURTEAMID ./install.sh
export PATH="$PWD/bin:$PATH"
iphone-drop send --show list cards/*.png
iphone-drop show 7
```

预检提示缺什么就先补什么。[安装指南](docs/setup.md)里有 XcodeGen、签名、多台设备和新终端的用法。

## 传过一次，接下来怎么用？

| 目的 | 命令 |
| --- | --- |
| 分享刚才那一整组 | `iphone-drop show all` |
| 只打开列表 | `iphone-drop show list` |
| 传入新文件并打开分享面板 | `iphone-drop send 01.png 02.png` |
| 传完读回校验 | `iphone-drop send --verify clip.mp4` |
| 查看最近一次回执 | `iphone-drop --json status` |
| 选旧批次的第 2 项 | `iphone-drop show 2 --batch 批次编号` |
| 移除直送里这一批的副本 | `iphone-drop discard 批次编号` |

副本按命令传入的顺序编号，例如 `0001.png`。本次在真机走到草稿的是 PNG。JPEG、HEIC、GIF、MOV、MP4 和 PDF 均可传给工具，接收应用是否支持、是否压缩，需要分别验证。

[命令行源码](bin/iphone-drop) · [iPhone 应用](ios/Sources/DirectDrop.swift) · [提交问题](https://github.com/cubxxw/iphone-drop/issues) · [MIT 许可证](LICENSE)
