# 一起改直送

第一次来，可以先试着让它选错图。这里最怕的情况是命令看起来成功了，手机上拿到的却是另一批文件。

## 手边没有 iPhone

在仓库根目录用 Python 3.9 或更新版本运行。

```bash
python3 examples/pick.py
python3 -m unittest discover -s tests -v
```

第一条命令演练一次超时。它应按原请求找回 `0007.png → 0002.png → 0011.png`，只发送一次。可以从 [test_example.py](tests/test_example.py) 里的错序用例入手，把回执换成缺一项，看看程序会不会误判。离线测试用临时文件和模拟设备，不需要签名。

## 手边有测试机

按[安装指南](docs/setup.md)准备好手机，确认当前分享已结束，再运行 `python3 examples/pick.py --live`。脚本新建 12 张测试图，只停在系统面板。收起面板后，用 `bin/iphone-drop discard 批次编号` 清理本次副本。

特别想知道两件事。你第一次在哪一步停了下来？你常用的接收应用会不会把 07、02、11 重新排序？请写清楚核对到哪一步，没测的地方留空就好。

## 报告问题或提交改动

- [报告故障](https://github.com/cubxxw/iphone-drop/issues/new?template=bug.yml)时用测试卡复现即可。终端日志、分享面板和照片可能带有私人信息，尽量用文字写出预期和实际结果。
- [建议用法](https://github.com/cubxxw/iphone-drop/issues/new?template=idea.yml)可以从你现在怎么操作讲起。比如，哪一步需要手工介入，接下来要把图交给谁。
- 改代码请附一个能暴露原问题的例子。改命令或回执时，同步更新帮助和 [Agent 示例](docs/agents.md)。改 iOS 应用时写清设备或模拟器、系统版本和核对结果。只改文字可直接提 PR。
- 不要上传设备标识、签名材料、路径、账号、联系人或私人原图。发现可能泄露文件或误发的漏洞，请走[私下报告](SECURITY.md)。

参与讨论请遵守[社区约定](CODE_OF_CONDUCT.md)。项目采用 [MIT 许可证](LICENSE)。
