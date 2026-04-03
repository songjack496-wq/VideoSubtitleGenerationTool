# SubGen 安装与分发说明

当前仓库提供两种分发方式。

## 1. 便携压缩包

这是当前默认推荐方式。

直接分发：
- `dist/release`
- 或将对应目录压缩后发给用户

优点：
- 不依赖额外安装器软件
- 适合早期测试、私发客户、小规模交付
- 可直接通过 `Start_SubGen.bat` 注入版本模式

## 2. Inno Setup 安装包

仓库提供安装脚本：
- `installer.iss`

脚本支持通过预处理宏切换版本模式，安装后的桌面图标、开始菜单图标和“安装完成后启动”都会走 `Start_SubGen.bat`，从而保持和便携版一致的 `SUBGEN_RELEASE_MODE` 行为。

默认模式是：
- `standard`

如需构建试用版或内测版安装包，可在编译时传入：
- `ReleaseMode=trial_7d`
- `ReleaseMode=internal_beta`

例如：

```powershell
ISCC.exe /DReleaseMode=trial_7d installer.iss
ISCC.exe /DReleaseMode=internal_beta installer.iss
```

生成文件名会自动带上模式后缀，例如：
- `SubGen-Setup-standard.exe`
- `SubGen-Setup-trial_7d.exe`
- `SubGen-Setup-internal_beta.exe`

## 当前建议

当前更建议：
1. 先用 `dist/release` 便携包发测试用户。
2. 若要做正式安装包，再按目标模式编译对应安装器。

## 如果继续使用 Inno Setup

1. 安装 `Inno Setup 6`
2. 先重新生成 `dist` 与 `dist/release`
3. 运行 `ISCC.exe installer.iss` 或带 `/DReleaseMode=...`
4. 在 `dist/installer` 中取出安装包

## 当前安装包包含

- `SubGen.exe`
- `Start_SubGen.bat`
- 商业发布评估
- 第三方组件说明
- 上线检查表
- `EULA` 模板
- 隐私政策模板
- 授权说明

## 注意

- 正式公开销售前，先替换授权密钥 `SUBGEN_LICENSE_SECRET`
- 正式商业发布前，建议补代码签名
- 若版本号变化，记得同步更新 `installer.iss`
