# SubGen 卖家发码流程

## 最简流程

1. 用户安装或解压软件
2. 用户打开菜单 `商业版 -> 复制机器码`
3. 用户把机器码发给你
4. 你在本地生成授权码
5. 你把授权码发给用户
6. 用户打开菜单 `商业版 -> 输入授权码激活...`

## 生成授权码命令

```powershell
D:\CodexMakeTools20260311\字幕生成工具\.python311\python.exe generate_license.py --customer "张三" --expires 2027-03-15 --machine 机器码 --print-code
```

在 `trial_30d` 或 `standard` 模式下，先设置密钥：

```powershell
$env:SUBGEN_LICENSE_SECRET = "替换成你自己的长随机密钥"
```

## 如果想同时存档许可证文件

```powershell
D:\CodexMakeTools20260311\字幕生成工具\.python311\python.exe generate_license.py --customer "张三" --expires 2027-03-15 --machine 机器码 --output 张三.subgenlic --print-code
```

## 建议的收费方式

- 早期测试用户：免费
- 个人版：年费或买断
- 老客户续费：更新到期时间后重新发码

## 续费方式

续费本质上就是重新生成一个更晚到期时间的新授权码。

## 注意

- 一台设备对应一个机器码
- 更换电脑通常需要重新发码
- 非内测模式下必须配置授权密钥 `SUBGEN_LICENSE_SECRET`
