# SubGen 真实双机授权验证方案

适用目标：
- 验证授权码单机绑定是否真实生效
- 验证 A 机授权码在 B 机不能激活
- 验证 B 机更换新码后可以正常激活
- 验证续费码在原机器上可更新到期时间

测试时间建议：
- 30 分钟内完成

测试环境：
- 机器 A：Windows 实机
- 机器 B：另一台 Windows 实机，机器码必须与 A 不同
- 测试包：
  - `SubGen-v1.1.0-trial_7d-portable.zip`
  - `SubGen-v1.1.0-standard-portable.zip`
- 发码脚本：
  - `generate_license.py`

## 测试前准备

1. 在卖家侧准备环境变量：
   - `SUBGEN_LICENSE_SECRET`
2. 准备两台机器都能运行便携包
3. 两台机器都清空历史许可和试用数据
4. 记录两台机器的机器码

## 一、机器码采集

### 机器 A

1. 启动 `trial_7d` 或 `standard` 包
2. 进入菜单 `商业版 -> 复制机器码`
3. 粘贴保存为 `MachineA.txt`

### 机器 B

1. 启动同版本包
2. 进入菜单 `商业版 -> 复制机器码`
3. 粘贴保存为 `MachineB.txt`

通过标准：
- A、B 两台机器码不同

失败标准：
- 两台机器码相同

## 二、A 机激活成功

1. 使用 A 机机器码发 1 个月授权：

```powershell
.\.python311\python.exe generate_license.py --customer "MachineA-Test" --machine <MachineACode> --months 1 --print-code
```

2. 在机器 A 中输入授权码激活
3. 重启软件
4. 查看 `商业版 -> 查看授权状态`

通过标准：
- 激活成功
- 显示客户名
- 显示到期时间
- 烧录按钮可用

失败时记录：
- 复现步骤
- 实际弹窗文案
- 预期结果

## 三、A 机授权码在 B 机激活失败

1. 复制 A 机授权码
2. 在机器 B 中输入同一枚授权码

通过标准：
- 明确提示机器码不匹配
- B 机不进入高级功能版
- 烧录按钮仍不可用

失败时记录：
- 复现步骤
- 实际弹窗文案
- 预期结果

## 四、B 机单独发码后激活成功

1. 使用 B 机机器码重新发码：

```powershell
.\.python311\python.exe generate_license.py --customer "MachineB-Test" --machine <MachineBCode> --months 1 --print-code
```

2. 在机器 B 中输入新授权码
3. 重启软件
4. 查看授权状态

通过标准：
- B 机激活成功
- A 机原授权不受影响
- B 机烧录按钮可用

## 五、A 机续费验证

1. 记录 A 机当前到期日
2. 使用 A 机机器码重新发一个更晚到期的新码：

```powershell
.\.python311\python.exe generate_license.py --customer "MachineA-Test" --machine <MachineACode> --expires 2026-05-31 --print-code
```

3. 在机器 A 中再次激活
4. 重启软件
5. 查看授权状态

通过标准：
- 到期日更新为新日期
- 客户名保持正确
- 烧录按钮仍可用

## 六、建议记录模板

每项至少记录：
- 测试项
- 结果：通过 / 失败 / 阻断
- 复现步骤
- 实际结果
- 预期结果
- 相关文件或截图路径

## 七、建议截图点

建议截以下界面：
- A 机机器码
- B 机机器码
- A 机激活成功界面
- B 机激活失败界面
- A 机续费前状态
- A 机续费后状态

## 八、最终判断标准

可判定“单机绑定通过”的条件：
- A 码只能在 A 机成功
- B 机无法使用 A 码
- B 机使用独立发码后可以成功

可判定“续费链路通过”的条件：
- 原机器再次输入更晚到期的新码后，到期日正确更新

## 九、建议直接使用的文件

建议外部复测时直接使用以下文件：
- `dist/release/SubGen-v1.1.0-trial_7d-portable.zip`
- `dist/release/SubGen-v1.1.0-standard-portable.zip`
- `generate_license.py`
- `REAL_DUAL_MACHINE_LICENSE_RESULT_TEMPLATE.md`
- `TEST_REPORT_2026-03-23.md`
