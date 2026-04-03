# SubGen v1.1.0 商业链路测试报告

测试时间：2026-03-23

测试目标：
- 验证 7 天试用
- 验证试用到期后降级
- 验证授权码激活
- 验证授权码绑定单机
- 验证按月续费是否可行
- 验证主功能：识别 -> 编辑 -> 导出 -> 烧录
- 验证中文路径、空格路径、普通英文路径输出

测试对象：
- `SubGen-v1.1.0-trial_7d-portable.zip`
- `SubGen-v1.1.0-standard-portable.zip`
- `jfk.wav`
- `jfk.mp4`

## 测试总结

本轮优先覆盖了“试用 -> 到期 -> 发码 -> 激活 -> 续费”商业闭环，并补测了主功能链路和路径兼容。

结论：
- 核心商业逻辑通过
- 主功能链路通过
- 路径兼容通过
- 打包版启动烟测基本通过
- 打包版首次离线模型加载已修复并回归通过
- 打包版 GUI 人工点击回归仍有一项阻断
- 当前剩余风险集中在 GUI 人工点击回归与真实双机验证

## 测试结果总表

| 项目 | 结果 | 说明 |
| --- | --- | --- |
| 7天试用 | 通过 | 首次运行生成 `trial.json`，剩余天数与到期日正确 |
| 试用到期后降级 | 通过 | 到期后降为基础版，烧录禁用，识别/编辑/导出保持可用 |
| 授权码激活 | 通过 | 正确机器码授权可激活并写入 `license.json` |
| 授权码绑定单机 | 通过 | 错误机器码授权被拒绝 |
| 按月续费 | 通过 | 重新发更晚到期的新码后，到期日正确更新 |
| 主功能识别 | 通过 | `jfk.wav` 成功识别 |
| 主功能编辑 | 通过 | 识别结果可修改并在导出后保留 |
| 主功能导出 | 通过 | `SRT/LRC/TXT` 均成功导出 |
| 主功能烧录 | 通过 | `jfk.mp4` 成功输出烧录视频 |
| 英文路径输出 | 通过 | 导出与烧录成功 |
| 空格路径输出 | 通过 | 导出与烧录成功 |
| 中文路径输出 | 通过 | 导出与烧录成功 |
| `trial_7d` 打包版启动烟测 | 通过 | 主窗口显示，生成 `trial.json` |
| `standard` 打包版未激活启动烟测 | 通过 | 主窗口显示，初始化正常 |
| `standard` 打包版已激活启动烟测 | 通过 | 预置有效 `license.json` 后可启动 |
| 打包版首次离线模型加载 | 通过 | 使用随包 `_MEI...\\subgen\\assets\\models`，日志显示 `Model loaded successfully` |
| 打包版 GUI 人工点击链路 | 阻断 | 当前终端环境下无法稳定完成桌面交互式验证 |

## 详细结果

### 1. 7天试用

结果：通过

验证方式：
- 在隔离数据目录中以 `trial_7d` 模式解析访问权限
- 首次访问后检查试用状态文件

实际结果：
- 生成 `trial.json`
- `started_at = 2026-03-23`
- 剩余 `7` 天
- 到期日为 `2026-03-29`
- 试用期内允许烧录

相关文件：
- `test_artifacts/test_runs/commercial_chain/trial_start/trial.json`
- `test_artifacts/test_runs/commercial_chain/results.json`

### 2. 试用到期后降级

结果：通过

复现步骤：
1. 在隔离数据目录手动写入过期试用记录
2. `started_at` 设置为 `2026-03-15`
3. 重新解析访问权限

实际结果：
- 状态显示基础版
- `days_left = 0`
- 烧录权限关闭
- 识别、编辑、导出能力仍保留

预期结果：
- 到期后降级为基础版
- 不允许继续使用烧录

相关文件：
- `test_artifacts/test_runs/commercial_chain/trial_expired/trial.json`
- `test_artifacts/test_runs/commercial_chain/results.json`

### 3. 授权码激活

结果：通过

复现步骤：
1. 读取当前机器码
2. 生成匹配当前机器码的授权码
3. 执行激活
4. 重新加载许可状态

实际结果：
- 激活成功
- 写入 `license.json`
- 重载后许可仍有效
- 激活后允许烧录

预期结果：
- 授权码能激活并持久化

相关文件：
- `test_artifacts/test_runs/commercial_chain/activation_success/license.json`
- `test_artifacts/test_runs/commercial_supplement/activation_persistence/license.json`
- `test_artifacts/test_runs/commercial_chain/results.json`
- `test_artifacts/test_runs/commercial_supplement/results.json`

### 4. 授权码绑定单机

结果：通过

复现步骤：
1. 使用错误机器码 `FFFFFFFFFFFFFFFF` 生成授权码
2. 在当前机器执行激活

实际结果：
- 激活失败
- 返回错误：`许可证机器码与当前设备不匹配`

预期结果：
- 非本机授权码应被拒绝

相关文件：
- `test_artifacts/test_runs/commercial_chain/results.json`

### 5. 按月续费

结果：通过

复现步骤：
1. 先生成并激活一个 1 个月授权
2. 再生成并激活一个更晚到期的新授权

实际结果：
- 首次到期日：`2026-04-22`
- 续费后到期日：`2026-05-22`
- 到期时间被正确更新

预期结果：
- 按月续费应通过“发一枚更晚到期的新码”实现

相关文件：
- `test_artifacts/test_runs/commercial_chain/results.json`

### 6. 主功能：识别 -> 编辑 -> 导出 -> 烧录

结果：通过

复现步骤：
1. 对 `jfk.wav` 执行识别
2. 修改首条字幕文本，追加 `[edited]`
3. 导出 `SRT/LRC/TXT`
4. 使用 `jfk.mp4` 和导出的字幕执行烧录

实际结果：
- 成功识别出 1 条字幕
- 编辑后的文本在导出后仍保留
- `SRT/LRC/TXT` 全部导出成功
- `jfk.mp4` 烧录成功生成输出视频

预期结果：
- 主流程四段全部可用

相关文件：
- `test_artifacts/test_runs/main_flow/results.json`
- `test_artifacts/test_runs/main_flow/english_path/jfk_output.srt`
- `test_artifacts/test_runs/main_flow/english_path/jfk_output.lrc`
- `test_artifacts/test_runs/main_flow/english_path/jfk_output.txt`
- `test_artifacts/test_runs/main_flow/english_path/jfk_subtitled.mp4`

### 7. 路径兼容：英文 / 空格 / 中文

结果：通过

验证场景：
- 英文路径
- 带空格路径
- 真实中文路径

实际结果：
- 三种路径下 `SRT/LRC/TXT` 导出均成功
- 三种路径下烧录视频均成功
- 未出现“文件已生成但界面报失败”的现象

相关文件：
- `test_artifacts/test_runs/main_flow/results.json`
- `test_artifacts/test_runs/main_flow_true_chinese/results.json`
- `test_artifacts/test_runs/main_flow/path with spaces/jfk_subtitled.mp4`
- `test_artifacts/test_runs/main_flow_true_chinese/中文路径/jfk_subtitled.mp4`

### 8. 打包版启动烟测

结果：通过

验证场景：
- `trial_7d` 便携包启动
- `standard` 便携包未激活启动
- `standard` 便携包预置有效授权启动

实际结果：
- 三种场景下均能启动进程
- 日志出现 `Main window shown`
- `trial_7d` 场景会生成 `trial.json`
- `standard` 已激活场景可读取预置 `license.json`

相关文件：
- `test_artifacts/gui_trial_data/subgen.log`
- `test_artifacts/gui_trial_data/trial.json`
- `test_artifacts/gui_standard_plain/subgen.log`
- `test_artifacts/gui_standard_licensed_repro/subgen.log`
- `test_artifacts/gui_standard_licensed_repro/license.json`

### 9. 打包版首次离线模型加载

结果：通过

修复内容：
1. 修正 `subgen/core/utils.py` 中 `model_storage_dir()` 的选择逻辑
2. 只要随包 `small.pt` 存在，就优先使用随包模型目录
3. 不再因为 `frozen` 打包态强制回退到用户数据目录

回归步骤：
1. 重新构建 `dist/SubGen.exe`
2. 重新打包 `trial_7d` 与 `standard` 便携包
3. 在当前不可联网环境启动打包版
4. 检查启动日志中的模型目录和预加载结果

实际结果：
- `trial_7d` 打包版日志显示：
  - `Using model dir: C:\\Users\\Administrator\\AppData\\Local\\Temp\\_MEI...\\subgen\\assets\\models`
  - `Model loaded successfully`
- `standard` 打包版日志显示：
  - `Using model dir: C:\\Users\\Administrator\\AppData\\Local\\Temp\\_MEI...\\subgen\\assets\\models`
  - `Model loaded successfully`
- 未再出现联网下载失败日志

预期结果：
- 打包版首次运行直接使用随包模型

相关文件：
- `subgen/core/utils.py`
- `test_artifacts/postfix_packaged/trial/subgen.log`
- `test_artifacts/postfix_packaged/standard/subgen.log`
- `dist/release/SubGen-v1.1.0-trial_7d-portable.zip`
- `dist/release/SubGen-v1.1.0-standard-portable.zip`

## 失败项

无。

## 阻断项

### 打包版 GUI 人工点击链路

结果：阻断

复现步骤：
1. 尝试直接启动解包后的 `SubGen.exe`
2. 在当前终端环境中等待 GUI 启动并准备进行桌面级点击验证

实际结果：
- 进程控制超时
- 当前会话可确认进程启动、日志落盘、桌面截图可抓
- 但窗口枚举仅发现 `PyInstaller Onefile Hidden Window`
- 仍未形成稳定、可复验的菜单级桌面交互结论

预期结果：
- 应可在真实 Windows 桌面环境完成启动、菜单激活、状态查看、烧录按钮状态切换等人工回归

相关文件：
- `dist/release/trial_7d/SubGen.exe`
- `dist/release/standard/SubGen.exe`
- `test_artifacts/gui_capture_trial/desktop.png`

## 风险项

1. 单机绑定目前验证的是错误机器码场景，不是两台真实设备 A/B 交叉实测。
2. 续费能力已验证逻辑可行，但卖家发码操作流程仍建议真人走查一次。
3. 打包版 GUI 手工回归尚未闭环。

## 是否可以进入小范围商业试卖

可以进入小范围商业试卖。

判断依据：
- 你当前商业策略 `7天试用 + 授权码收费 + 单机绑定 + 按月续费` 已完成核心验证
- 主功能链路可用
- 路径兼容通过
- 商业闭环本身无阻断失败
- 打包版启动基本正常
- 打包版首次离线模型加载已回归通过

限制条件：
- 在扩大销售前，建议补一轮真实桌面环境的打包版 GUI 人工回归
- 在跨设备正式售卖前，建议再做一次真实 A/B 机器绑定验证
