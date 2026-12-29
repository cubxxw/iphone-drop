# 直送 · iPhone Drop

**把 12 张图传到测试 iPhone。想把第 7 张放在最前面，再接第 2 和第 11 张？不用重传。**

```bash
iphone-drop send --show list cards/*.png &&
  iphone-drop show 7,2,11
```

以前我让 Agent 给 iPhone 发图，它会在 Mac 上起一个临时网页，把图片打包，再用 Safari 下载、解压。等到要换张封面，还得去手机上翻文件。

这台测试机平时就连着 Xcode。我给它装了个小应用，借用现成的连接把文件放进去。Mac 上敲 `iphone-drop show 7,2,11`，手机就按这个顺序把图交给系统分享面板。

换顺序能省下重传和翻文件的步骤，等面板弹出来还是有快有慢。12 张图已在手机上时，我用无线连接[连续试了 5 次](docs/verification.md)，从重选到确认面板打开，中位数是 **7.02 秒**，最快 4.27 秒，最慢 9.01 秒。

## 图到了，草稿里也对吗？

我拿同一组图存了两篇小红书草稿。一篇只放「07 日落」，另一篇从 01 排到 12。下面是重新打开草稿后截取的四个画面。

[![第一篇只有 07，第二篇分三段滑到最后一张 12](media/drafts.gif)](docs/verification.md)

直送负责打开分享面板。选小红书、写文案和存稿用的是 [iPhone-use](https://github.com/zhongerxin/iPhone-use)。三张图重排的那次只验到面板，接收应用还可能改顺序。

[横屏实录 · 22 秒](https://github.com/cubxxw/iphone-drop/releases/download/v0.1.0/iphone-drop.mp4) · [手机看竖版](https://github.com/cubxxw/iphone-drop/releases/download/v0.1.0/iphone-drop-x.mp4) · [核对每一步](docs/verification.md) · [接入 Agent](docs/agents.md)

## 值得装吗？

我会给反复测分享流程的 iPhone 装。你需要一台 Mac，能用 Xcode 把自己签名的应用装到手机上。默认用 USB 选机。已配对、Xcode 能通过无线连接的设备，也可以[指定设备](docs/setup.md)。直送不需要中转服务器或照片权限。

偶尔给自己发一张图，我会直接用隔空投送。要测试从相册选图，得先把素材导入照片图库。[几种传图工具的区别](docs/alternatives.md)

## 不接手机，先试试选图顺序

```bash
git clone https://github.com/cubxxw/iphone-drop.git
cd iphone-drop
swift demo/cards.swift && bin/iphone-drop plan --show 7,2,11 cards/*.png
```

在 Mac 上运行。脚本新建 `cards` 目录，生成 12 张编号卡。同名目录已存在时会停下，避免覆盖原图。`plan` 只读本地文件，按顺序列出文件名和大小。

```text
07  07.png  166,382 字节
02  02.png  169,718 字节
11  11.png  156,960 字节
共 12 项，选中 3 项，只在 Mac 预览。
```

想看 Agent 超时后怎么找回原请求，可以直接运行 `python3 examples/pick.py`。[离线演练的代码在这里](examples/pick.py)。

## 接上测试机

Mac 上需要 Python 3.9+、完整的 Xcode 和 XcodeGen。iPhone 需要 iOS 17 或更新版本。首次配对用 USB 连接，解锁并信任这台 Mac，开启开发者模式。

```bash
bin/iphone-drop doctor
```

先按提示补齐环境，再在 Xcode 登录开发账号。把 `YOURTEAMID` 换成自己的十位 [Team ID](https://developer.apple.com/help/glossary/team-id/)。从 0.1 [升级](docs/setup.md)时也要重新安装，手机端更新后才能多选和查历史。

```bash
TEAM_ID=YOURTEAMID ./install.sh
```

安装成功后，下面这段会新建临时目录，只发送刚生成的测试图。手机会弹出第 7 张的分享面板。

```bash
export PATH="$PWD/bin:$PATH"
demo=$(mktemp -d) &&
  swift demo/cards.swift "$demo/cards" &&
  iphone-drop send --show 7 "$demo"/cards/*.png
```

收起面板，试试 `iphone-drop show 7,2,11`。三张图用的还是上一批文件。多任务运行时请[明确指定批次](docs/agents.md)。签名、配对和换终端的用法见[安装指南](docs/setup.md)。

## 传过一次，接下来怎么用？

| 目的 | 命令 |
| --- | --- |
| 只选第 7 张 | `iphone-drop show 7` |
| 分享刚才那一整组 | `iphone-drop show all` |
| 只打开列表 | `iphone-drop show list` |
| 传入新文件并打开分享面板 | `iphone-drop send 01.png 02.png` |
| 传完读回校验 | `iphone-drop send --verify clip.mp4` |
| 查看最近一次回执 | `iphone-drop --json status` |
| 选旧批次的第 2 项 | `iphone-drop show 2 --batch 批次编号` |
| 移除直送里这一批的副本 | `iphone-drop discard 批次编号` |

副本按命令传入的顺序编号，例如 `0001.png`。我用 PNG 在真机上存过草稿。命令也接受 JPEG、HEIC 和 GIF 图片，MOV、MP4 视频以及 PDF。接收应用能否打开、会不会压缩，需要分别验证。

## 你在哪一步卡住了？

如果你也试了这组图，我最想知道两件事。第一次安装，哪一步让你停了下来？换成你常用的应用，收到的还是 07 → 02 → 11 吗？

[报告故障](https://github.com/cubxxw/iphone-drop/issues/new?template=bug.yml) · [提个用法](https://github.com/cubxxw/iphone-drop/issues/new?template=idea.yml) · [参与开发](CONTRIBUTING.md) · [私下报告安全问题](SECURITY.md)

[命令行源码](bin/iphone-drop) · [iPhone 应用](ios/Sources/DirectDrop.swift) · [Agent 技能](skills/iphone-drop/SKILL.md) · [MIT 许可证](LICENSE)
