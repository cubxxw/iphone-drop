# 同样是传 12 张图，你要在哪儿看到它们？

直送最适合这样的任务。素材已经到了测试机，现在想换张封面，再把顺序改成 07 → 02 → 11。接收应用要支持从系统分享面板收图。要测应用内的相册选择器，用下面的图库方案更合适。

| 想完成的事 | 值得先看 | 具体差别 |
| --- | --- | --- |
| 把文件交给旁边的一台设备 | [LocalSend CLI](https://github.com/localsend/localsend/blob/v1.19.1/README.md#command-line-interface) | 可以用别名或 IP 指定接收端，一次发文件和目录。日常跨平台传文件很方便，后续如何打开由接收端决定。 |
| 在手机的相册选择器里测试导入 | [PhotoBridge](https://github.com/junyudev/photobridge) | 用 PhotoKit 操作照片图库，支持导入和相簿管理。服务需要应用留在前台，可按需评估图库权限。 |
| 把大视频送到离线真机 | [Ghosthand 的真机指南](https://github.com/ghosthand-dev/ghosthand/blob/main/docs/send-media.md) | 文档给了 USB 传进 VLC、再从「文件」存到照片的做法。虚拟设备的直接入库命令不能原样套到真机上。 |
| 从电脑控制手机，确认接收应用真的拿到了图 | [iPhone-use](https://github.com/zhongerxin/iPhone-use) 或 [Agent Device](https://github.com/callstack/agent-device/blob/main/website/docs/docs/commands.md) | 可以继续检查界面、选择目标应用和验证结果。直送只负责把这组选好的文件交给 iOS。 |

## 为什么单独做

iPhone-use 的 [PR #32](https://github.com/zhongerxin/iPhone-use/pull/32) 提议通过 USB 把原图导入照片图库，并用请求号查结果。2026 年 12 月 29 日核对时仍未合并。它把超时当成待确认状态，这点值得借鉴。直送查的是某次启动的回执，不会为后来重新执行的 `send` 自动去重。

目前文件直接放进自己签名的应用目录，能反复选用，需要时整批清理。代价是要先给测试机装一个应用。Mac 上只有命令行也能用，选择后续操作手机的工具时可以按现有环境来。

以上按各项目公开的命令和文档比较。只有[直送的记录](verification.md)来自这里的实机操作，没有做跨工具测速。
