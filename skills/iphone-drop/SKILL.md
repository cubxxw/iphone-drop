---
name: iphone-drop
description: 在 Mac 上用已安装的 iphone-drop 把本地图片、视频或 PDF 送到已配对的开发测试 iPhone，按编号重选、打开 iOS 分享面板，或核对超时请求。适合测试分享流程和准备草稿素材。
---

先核对用户授权的设备、文件、顺序和终点。用 `iphone-drop --json doctor` 看配对和工具链。多台设备时显式指定 `IPHONE_DROP_DEVICE`。找不到命令或手机端过旧时参考[安装指南](https://github.com/cubxxw/iphone-drop/blob/main/docs/setup.md)。

用参数数组传递路径，保留用户的顺序。先用 `iphone-drop --json plan 文件…` 检查编号。用 `iphone-drop --json send --show list 文件…` 传入一批。需要核对原件时加 `--verify`。保存返回的 `batch` 和 `request`，核对 `ready`、`total` 和 `bytes`。

已有批次时直接用 `iphone-drop --json show 7,2,11 --batch 批次编号`，按目标替换序号。对照 `selected` 检查返回的文件顺序。每次 send、show 和 discard 都会重启直送，先处理手机上未完成的分享。切换任务时显式使用自己的批次。

`send` 或 `show` 出现 `uncertain` 时，按返回的两个编号执行 `iphone-drop --json status --batch 批次编号 --request 请求编号`，核对两个编号和启动结果。裸 `status` 可能属于其他任务。结果不明时先检查手机，不要自动重发。`discard` 会删除整批历史。清理结果未知时只查最近状态，核对两个编号和 `discarded`，不匹配就保留未知。

历史回执里的 `presented` 只证明当时打开过分享面板。继续操作前重新看手机。若目标还包括存草稿，使用已授权的手机控制工具核对接收应用、预览顺序和标题，保存后重开核对。不要将草稿授权扩大为发帖或发消息。回报看到的最后一步以及还没验证的部分。
