# SubGen 第三方组件说明

本文档用于商业发布时随安装包或压缩包一并提供。

## 当前核心依赖

### PySide6

- Package: `PySide6`
- Version: `6.9.1`
- 用途：桌面图形界面
- 备注：正式商业分发前应继续核对 `LGPL` 合规动作

### openai-whisper

- Package: `openai-whisper`
- Version: `20231117`
- License: `MIT`
- 用途：语音转写

### torch

- Package: `torch`
- Version: `2.1.0+cpu`
- License: `BSD-3-Clause`
- 用途：Whisper 推理运行时

### numpy

- Package: `numpy`
- Version: `1.26.2`
- License: `BSD-style`
- 附加说明：二进制分发中包含其他附属许可文本，正式发布时应保留其原始许可说明

### psutil

- Package: `psutil`
- Version: `5.9.8`
- License: `BSD-3-Clause`
- 用途：进程和系统信息支持

### imageio-ffmpeg

- Package: `imageio-ffmpeg`
- Version: `0.6.0`
- License: `BSD-2-Clause`
- 用途：提供 `ffmpeg` 可执行程序访问能力

## 你发布时至少要做的事

- 保留第三方组件名称、版本和许可证类型
- 在安装包、压缩包或官网下载页中提供许可证入口
- 对包含附加许可证文本的依赖保留原始声明
- 在 GUI 或安装目录提供“第三方组件说明”入口

## 当前结论

当前版本已经避开了原先 `PyQt6 GPL` 的主要闭源分发阻塞。

但只要你正式对外卖，就仍然应该把许可证说明、隐私政策、用户协议和安装分发流程一起补齐。
