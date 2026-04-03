# SubGen 下载发布指南

## 当前推荐分发方式

现阶段建议采用“双链接分发”：

1. 主下载：百度网盘
2. 备用下载：Gitee Release 或 GitHub Releases

这样做的原因：

- 百度网盘更适合国内普通用户
- Release 页面更适合版本留档和备用下载
- 其中一个链接失效时，还有备用入口

## 当前推荐发布文件

建议按三套版本发布：

- `internal_beta`（内测）
- `trial_30d`（30 天试用）
- `standard`（基础版 + 高级功能授权）

可一键生成三套压缩包：

```powershell
powershell -ExecutionPolicy Bypass -File .\build_all_variants.ps1 -Version 1.1.0
```

输出目录：

- `dist/release/SubGen-v1.1.0-internal_beta-portable.zip`
- `dist/release/SubGen-v1.1.0-trial_30d-portable.zip`
- `dist/release/SubGen-v1.1.0-standard-portable.zip`

如需单独打包某一版：

```powershell
powershell -ExecutionPolicy Bypass -File .\build_release.ps1 -Mode internal_beta
powershell -ExecutionPolicy Bypass -File .\build_release.ps1 -Mode trial_30d
powershell -ExecutionPolicy Bypass -File .\build_release.ps1 -Mode standard
```

## 建议的发布页面结构

### 标题

SubGen 字幕生成工具

### 简介

本地字幕识别、字幕编辑、字幕烧录工具。支持视频和音频导入，支持导出 `SRT / LRC / TXT`，支持授权码激活专业版。

### 下载方式

- 百度网盘下载
- Gitee Release 下载

### 使用流程

1. 下载并解压
2. 运行 `Start_SubGen.bat`
3. 导入音视频文件
4. 生成字幕并导出
5. 需要专业版时，复制机器码并输入授权码激活

### 常见提示

- 首次识别可能需要下载模型
- 更换电脑后需要重新生成授权码
- 授权码与机器码绑定

## 建议的版本命名

压缩包建议命名为：

- `SubGen-v1.1.0-internal_beta-portable.zip`
- `SubGen-v1.1.0-trial_30d-portable.zip`
- `SubGen-v1.1.0-standard-portable.zip`

后续正式版可以统一：

- `SubGen-v版本号-portable.zip`
- `SubGen-v版本号-setup.exe`

## 发布前检查

- [ ] 检查 `SubGen.exe` 是否为最新版本
- [ ] 检查三套压缩包是否为最新版本
- [ ] 检查授权说明是否已附带
- [ ] 检查卖家发码说明是否已附带
- [ ] 检查版本号是否与文案一致
- [ ] 检查 `LICENSE_SECRET_SETUP.md` 与 `GUI_REGRESSION_CHECKLIST.md` 已附带

## 当前建议

你现在可以先这样做：

1. 内测阶段先发 `internal_beta`
2. 公开测试阶段发 `trial_30d`
3. 正式收费阶段发 `standard`
