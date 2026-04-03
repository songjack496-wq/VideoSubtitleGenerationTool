# SubGen 测试交接总结

## 当前目标

本项目当前目标不是继续扩功能，而是验证以下商业化流程是否稳定：

1. 新用户先获得 `7 天试用版`
2. 试用期内可完整体验核心功能
3. 试用到期后降级
4. 用户付费后，通过授权码恢复高级功能
5. 授权码需要绑定单台机器
6. 授权码需要支持按月续费

## 当前商业策略

- 试用版模式：`trial_7d`
- 正式收费模式：`standard`
- 内测全功能模式：`internal_beta`

试用逻辑：
- 首次运行会记录试用开始时间
- 试用期为 `7` 天
- 试用期内开放高级功能
- 试用到期后回到基础版

收费逻辑：
- 先试用 7 天
- 后续通过授权码收费
- 授权码绑定机器码
- 授权码按到期时间控制
- 月付用户本质上是“重新发一个更晚到期的新授权码”

## 当前可交付包

建议测试优先使用以下便携包：

- 7 天试用包：
  [SubGen-v1.1.0-trial_7d-portable.zip](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/dist/release/SubGen-v1.1.0-trial_7d-portable.zip)
- 正式收费包：
  [SubGen-v1.1.0-standard-portable.zip](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/dist/release/SubGen-v1.1.0-standard-portable.zip)
- 内测全功能包：
  [SubGen-v1.1.0-internal_beta-portable.zip](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/dist/release/SubGen-v1.1.0-internal_beta-portable.zip)

当前主程序产物：
- [SubGen.exe](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/dist/SubGen.exe)

## 卖家发码方式

用户侧：
1. 打开软件
2. 进入 `商业版 -> 复制机器码`
3. 把机器码发给卖家

卖家侧常用命令：

按 1 个月发码：

```powershell
.\.python311\python.exe generate_license.py --customer "张三" --machine 用户机器码 --months 1 --print-code
```

按 7 天发码：

```powershell
.\.python311\python.exe generate_license.py --customer "张三" --machine 用户机器码 --days 7 --print-code
```

按指定到期日发码：

```powershell
.\.python311\python.exe generate_license.py --customer "张三" --machine 用户机器码 --expires 2026-04-21 --print-code
```

生成许可证文件并同时输出激活码：

```powershell
.\.python311\python.exe generate_license.py --customer "张三" --machine 用户机器码 --months 1 --output 张三.subgenlic --print-code
```

注意：
- 正式试用版和正式收费版下，先配置环境变量 `SUBGEN_LICENSE_SECRET`
- 更换机器后，需要重新发码
- 月付续费就是重新发一个新授权码

## 已完成修复

本轮已完成并验证的关键修复：

1. `FFmpeg` 查找路径已修复
   现在会正确查找 `subgen/bin`
2. `FFmpeg` 已纳入打包配置
3. 中文输出路径烧录误报失败已修复
4. 空机器码激活后签名失效的问题已修复
5. 安装器已改为通过 `Start_SubGen.bat` 注入模式
6. 商业逻辑已从 `30 天试用` 调整为 `7 天试用`
7. 发码脚本已支持 `--days` 与 `--months`

## 已验证通过项

以下项目已经做过烟雾验证：

- Whisper 识别 `jfk.wav`
- 字幕导出 `SRT/LRC/TXT`
- SRT roundtrip 解析
- 视频烧录
- 中文输出路径烧录
- `ffmpeg` 默认路径可用
- 空机器码授权激活
- 机器绑定授权激活
- `trial_7d` 模式显示正确
- 旧 `trial_30d` 环境变量可兼容映射到 `trial_7d`
- `generate_license.py --months 1` 可生成单机月付授权码

## 测试线程重点验证项

请测试线程重点验证以下内容。

### 1. 7 天试用链路

- 使用 `trial_7d` 包启动
- 首次打开后显示 `7天试用版`
- 查看授权状态时，剩余天数和到期日期正确
- 试用期内烧录按钮可用

### 2. 到期后降级逻辑

- 人工修改试用记录或构造过期场景
- 验证软件降级为基础版
- 验证烧录按钮禁用
- 验证识别、编辑、导出仍可用

### 3. 授权码激活链路

- 复制机器码
- 使用正确机器码生成授权码
- 输入授权码后激活成功
- 重启软件后授权仍有效
- 状态页显示客户名、到期时间、机器码

### 4. 单机绑定

- 用 A 机器生成的授权码
- 在 B 机器上激活
- 应明确提示机器码不匹配

### 5. 月付续费链路

- 先发 1 个月授权码
- 激活成功
- 再发一个新的、更晚到期的授权码
- 再次激活后，到期时间应更新

### 6. 非法授权码

- 空授权码
- 错误前缀
- 随机字符串
- 已过期授权码

预期：
- 都应给出明确错误提示

### 7. 媒体主流程

- 导入音频：`test_artifacts/media/jfk.wav`
- 导入视频：`test_artifacts/media/jfk.mp4`
- 识别后编辑字幕
- 导出 `SRT/LRC/TXT`
- 烧录视频成功

### 8. 路径兼容性

- 英文路径输出
- 带空格路径输出
- 中文路径输出

预期：
- 烧录成功
- 不应出现“文件已生成但界面报失败”

## 建议测试素材

可直接使用：

- [jfk.wav](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/test_artifacts/media/jfk.wav)
- [jfk.mp4](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/test_artifacts/media/jfk.mp4)
- [jfk.mp3](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/test_artifacts/media/jfk.mp3)

已有测试输出样例：

- [burn_unicode_path_fixed/输出视频.mp4](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/test_artifacts/outputs/burn_unicode_path_fixed/输出视频.mp4)
- [license_smoke_fixed/license.json](/D:/CodexMakeTools20260311/VideoSubtitleGenerationTool/test_artifacts/outputs/license_smoke_fixed/license.json)

## 当前残留风险

当前仍建议测试线程额外关注：

1. 安装包未在本机完成实际编译验证
   原因：当前环境未安装 Inno Setup 编译器
2. 仍以手工回归和烟雾测试为主
   还没有完整自动化回归套件
3. 大体积 one-file 打包产物首次启动速度与杀毒误报风险未充分验证

## 结论

当前版本已经基本满足你的商业方案：

- 可先给用户 7 天试用
- 可按机器码控制授权
- 可按月收费
- 可通过授权码做单机续费

建议测试线程现在重点验证“试用 -> 到期 -> 发码 -> 激活 -> 续费”这一整条商业闭环，而不是继续关注新功能开发。
