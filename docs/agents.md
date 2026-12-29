# 让 Agent 接手分享

先说明你要在哪个环节停下来。例如，准备一篇图集并存到草稿箱，或者只弹出系统面板供人选择。两个目标需要不同证据。

## 先跑一次

在仓库根目录运行 `python3 examples/pick.py`。它用模拟回执演练两个任务交错、一次超时和一次查询。你会看到 `0007.png → 0002.png → 0011.png`，不会连接手机。

装好新版直送后，运行 `python3 examples/pick.py --live`。脚本会生成一组新的测试图，自动带上自己的批次号，核对文件顺序和大小，停在手机的分享面板。它会重启直送，请先处理完正在进行的分享。手机上一次只有一个前台界面，不同任务的回执可以分别查，操作手机时仍要轮流来。

[查看 Python 示例](../examples/pick.py) · [安装和升级](setup.md)

## 给 Agent 的示例任务

> 把我指定的 12 张图按文件名排序，传到已配对的测试 iPhone。依次选第 7、2、11 张，核对回执。停在系统分享面板，不选接收人。

使用支持 [Agent Skills](https://agentskills.io/specification) 的工具时，可以把仓库里的 [iphone-drop](../skills/iphone-drop/SKILL.md) 目录复制到技能目录。比如 Codex 用户可在仓库根目录运行以下命令。它会保留已有的同名技能。还要确保 Agent 能在 PATH 中找到 `iphone-drop`。

```bash
dest="${CODEX_HOME:-$HOME/.codex}/skills/iphone-drop"
mkdir -p "$(dirname "$dest")" && mkdir "$dest" &&
  cp skills/iphone-drop/SKILL.md "$dest/"
```

## 读取结果

不要依赖“上一次传的文件”。任务 A 传完图，任务 B 也可能刚传完。A 需要用自己拿到的 `batch`。

```bash
iphone-drop --json send --show list cards/*.png
# 从上一步的 JSON 里取出 batch，替换下面的「批次编号」
iphone-drop --json show 7,2,11 --batch 批次编号
```

`--json` 模式向标准输出写一个 JSON 对象。先检查退出码，再看 `state`。命令失败时读 `error`。`doctor` 的环境检查未通过时退出码也是 1，具体原因在 `checks` 里。同一批文件可以打开多次，每次有独立的 `request`。`total` 是整批文件数，`selected` 和 `bytes` 按所选顺序对应。这个例子应返回 `["0007.png","0002.png","0011.png"]`。不同应用收图后可能重新排序。

| 手机回执 | 已经确认的事实 | 下一步可以检查什么 |
| --- | --- | --- |
| `ready` | 手机能读取这一批文件 | 判断数量和大小，需要原件比对时在发送时加 `--verify` |
| `presented` | 系统分享面板已打开 | 查看预览和目标应用入口 |
| `dismissed` | 分享面板收起 | 先检查手机当前页面 |
| `activity_finished` | 系统分享服务报告完成 | 在接收应用里检查是否真的收到 |
| `discarded` | 直送内的指定批次已清除 | 其他应用内的副本仍由各自管理 |

在手机端，用辅助功能标识 `share.7` 选择第 7 项，`share.all` 选择整组。长列表里的项目可能需要先滚动到可见区域。系统面板也会显示联系人，务必核对目标应用，不能按固定坐标点击最近联系人。

## 如果目标是存草稿

可以让 [iPhone-use](https://github.com/zhongerxin/iPhone-use) 接手。先检查它自己的控制通道是否就绪。直送能通过无线连接送图，不保证手机控制也能连上。说明接收应用、标题和允许做到哪一步。例如「在小红书存为本地草稿，重开核对三张图的顺序，不发布」。收到 `presented` 时还没有任何存稿证据。

## 回执丢失或图片不对

如果 `send` 或 `show` 启动后没等到回执，命令会以非零退出码返回 `uncertain`、`batch` 和 `request`。保留这两个编号，先查原请求。

```bash
iphone-drop --json status --batch 批次编号 --request 请求编号
```

这条命令只读该次启动的第一份回执。历史里的 `presented` 表示当时打开过面板。继续操作前先核对手机当前画面。普通 `status` 查的是最近一次状态，可能属于别的任务，也可能是手动收起面板后的结果。两种查询都要看 `state`，单凭退出码 0 只能说明读到了记录。历史回执在直送的批次目录里，清理批次时一并删除。若 `discard` 返回 `uncertain`，只能在最近状态里核对 `discarded` 和两个编号。对不上就保留未知，别再次清理。

查不到、编号不匹配或手机仍在断线，都按结果未知处理。先检查手机，不要自动重发。传输中断不能续传，大文件可用 `send --verify` 读回核对。进程被强制结束且没有拿到两个编号时，只能结合现场和最近状态人工判断。

真机测试出现过一次旧编辑页挡住新图。操作前先确认旧页是否还有没保存的内容。确认旧页已经处理完，回到草稿列表。确实需要重开时，保留原先的批次和选择顺序，例如 `iphone-drop show 7,2,11 --batch 批次编号`。预览里的编号要和预期一致，保存后也要重开草稿核对。

[回到首页](../README.md)
