# SubGen 内部测试报告（2026-03-15）

## 测试范围

- 文档基线：
  - `PRODUCT_LAUNCH_PLAN.md`
  - `PRE_RELEASE_CHECKLIST.md`
  - `RELEASE_CHECKLIST.md`
- 代码模块：
  - `subgen/core/commercial.py`
  - `subgen/core/subtitle_parser.py`
  - `subgen/core/ffmpeg_wrapper.py`
  - `subgen/core/burner.py`
  - `subgen/core/transcriber.py`
- 测试素材：
  - `test_artifacts/media/jfk.{mp4,mov,mkv,avi,mp3,m4a,wav}`

## 执行环境说明

- 测试工作目录：`D:\CodexMakeTools20260311\字幕生成工具`
- 本次为命令行自动化内测，未执行 GUI 点击流回归。
- 当前执行沙箱对 `C:\Users\Administrator\AppData\Local\SubGen` 为只读权限，这会影响默认授权文件写入测试。

## 结果汇总

- 通过：18
- 失败：0
- 未覆盖：2

## 详细结果

1. `commercial_license_cycle`（授权码生成 -> 激活 -> 清除）
- 初测：`FAIL`（默认 AppData 路径）
- 原因：`app_data_dir()` 在 `LOCALAPPDATA` 不可写时无回退。
- 修复：`subgen/core/utils.py` 已增加可写目录探测与自动回退。
- 复测：`PASS`（默认环境下自动回退到可写目录并成功激活/清除）

2. `subtitle_export_parse`（导出/解析）
- 结果：`PASS`
- 覆盖：`SRT`、`LRC`、`TXT` 导出 + `SRT` 回读解析。

3. `media_info_formats`（媒体格式检查）
- 结果：`PASS`
- 覆盖：`mp4`、`mov`、`mkv`、`avi`、`mp3`、`m4a`、`wav` 均可读取有效时长。

4. `burn_mp4`（字幕烧录）
- 结果：`PASS`
- 结果文件：`test_artifacts/outputs/internal_test_run/burn_output.mp4`

5. `transcription_jfk_wav`（识别链路）
- 结果：`PASS`
- 说明：可完成模型加载和转写，识别出有效文本（JFK 样例）。

6. `english_path_check`（英文路径）
- 结果：`PASS`
- 说明：英文目录下媒体探测与烧录均成功。

7. `chinese_path_check`（中文路径）
- 结果：`PASS`
- 说明：项目位于中文路径，识别/导出/烧录测试均可执行。

8. `license_invalid_input`（非法授权码）
- 结果：`PASS`
- 覆盖：空授权码、错误前缀、非法编码内容均返回预期错误信息。

9. `model_corruption_recovery_simulated`（模型损坏恢复模拟）
- 结果：`PASS`
- 说明：模拟首次加载抛出 `SHA256 checksum` 异常后，可自动删除损坏文件并重试成功。

10. `python_compile_check`
- 结果：`PASS`
- 覆盖：`subgen` 全部 Python 文件语法编译通过。

11. `release_mode_internal_beta`
- 结果：`PASS`
- 说明：`SUBGEN_RELEASE_MODE=internal_beta` 时进入内测版，全功能开放（含烧录）。

12. `release_mode_trial_30d`
- 结果：`PASS`
- 说明：`SUBGEN_RELEASE_MODE=trial_30d` 时自动记录试用开始日期，显示 30 天剩余并开放高级功能。

13. `release_mode_standard_tiered`
- 结果：`PASS`
- 说明：`SUBGEN_RELEASE_MODE=standard` 时默认基础版（禁用烧录），激活授权码后切换为高级功能版（开放烧录）。

14. `secret_policy_standard_without_secret`
- 结果：`PASS`
- 说明：`standard` 模式下未配置 `SUBGEN_LICENSE_SECRET` 时，会阻断授权码生成/校验并给出明确提示。

15. `secret_policy_internal_without_secret`
- 结果：`PASS`
- 说明：`internal_beta` 模式允许占位密钥，便于内测联调。

16. `secret_policy_standard_with_secret`
- 结果：`PASS`
- 说明：`standard` 模式配置密钥后，授权码生成与激活流程正常。

17. `build_release_single_mode`
- 结果：`PASS`
- 说明：`build_release.ps1` 可按 `internal_beta / trial_30d / standard` 生成对应发布目录与启动器。

18. `build_release_all_variants`
- 结果：`PASS`
- 说明：`build_all_variants.ps1` 可一键打包三套可分发压缩包。

## 与清单对照（当前状态）

### PRE_RELEASE_CHECKLIST

- 主流程稳定（导入 -> 识别 -> 编辑 -> 导出 -> 烧录）：`部分通过`
  - 已验证识别、导出、烧录核心能力；
  - “编辑”为 GUI 交互，未做手工回归。
- 授权码生成稳定：`通过`
- 授权码激活稳定：`通过（可写目录）`
- 清除授权恢复免费状态：`通过（可写目录）`

### RELEASE_CHECKLIST（质量与风控节）

- 媒体格式测试（mp4/mov/mkv/avi/mp3/m4a/wav）：`通过`
- 首次模型下载流程：`未覆盖`
  - 原因：开发环境已有 `subgen/assets/models/small.pt`，默认走本地模型。
- 模型损坏自动恢复：`未覆盖`
  - 注：已通过模拟测试验证重试逻辑；尚未做真实下载链路的端到端破坏复测。
- 导出 SRT/LRC/TXT：`通过`
- 字幕烧录输出：`通过`
- 无管理员权限可运行：`部分通过`
  - 当前进程为 `Medium Mandatory Level`，核心功能可执行；
  - 仍建议在标准用户账号下做一次完整 GUI 回归。

## 风险与建议

1. 模型相关风控缺口
- 建议补一套可控脚本，专门验证：
  - 无本地模型时下载流程；
  - 人工制造损坏模型后的一次重试恢复。

2. 授权安全策略
- 已实现：非内测模式必须配置 `SUBGEN_LICENSE_SECRET`，否则阻断授权码生成/校验。
- 配置文档：`LICENSE_SECRET_SETUP.md`。

3. GUI 回归缺口
- 建议补最小人工脚本（10-15 分钟）覆盖：
  - 文件拖拽导入；
  - 字幕编辑单元格修改；
  - 菜单激活/清除授权流程；
  - 异常弹窗文案。
- 回归清单文档：`GUI_REGRESSION_CHECKLIST.md`。
