# SubGen 授权密钥配置指南

## 目的

为了避免使用默认占位密钥上线，`trial_30d` 和 `standard` 模式下会强制要求配置授权密钥。

环境变量名：

- `SUBGEN_LICENSE_SECRET`

## PowerShell（当前会话）

```powershell
$env:SUBGEN_LICENSE_SECRET = "替换成你自己的长随机密钥"
```

## PowerShell（持久化到当前用户）

```powershell
[Environment]::SetEnvironmentVariable(
  "SUBGEN_LICENSE_SECRET",
  "替换成你自己的长随机密钥",
  "User"
)
```

设置后请重开终端，再执行授权码生成或验证。

## 生成授权码示例

```powershell
.\.python311\python.exe .\generate_license.py `
  --customer "张三" `
  --expires "2027-03-16" `
  --machine "用户机器码" `
  --print-code
```

## 注意事项

- 内测模式 `internal_beta` 允许不配密钥，便于快速验证。
- 公开测试和正式发布前，务必确认密钥已配置且不为默认值。
- 密钥一旦更换，旧密钥签发的授权码将无法通过校验。

