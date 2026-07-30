# OneNET Token Generator

一个用于生成中国移动 OneNET 平台产品级鉴权 TOKEN 的轻量级桌面工具。

工具提供简单的图形界面，只需填写产品 ID、产品密码和 `et` 过期时间，即可在本地完成
TOKEN 计算、复制与使用。整个生成过程不需要联网，也不会主动上传产品信息。

## 功能特点

- 图形化操作，无需手动编写签名代码
- 支持自定义 `et`（Unix 时间戳）
- `et` 留空时自动使用默认值 `7956886942`
- 产品密码默认以圆点遮挡，可手动切换显示
- 一键生成并复制鉴权 TOKEN
- 自动检查空值、无效 Base64 密码和非法时间戳
- 仅使用 Python 标准库，无第三方运行依赖
- 可打包为独立 Windows EXE，无需安装 Python

## 界面参数

| 参数 | 说明 |
| --- | --- |
| 产品 ID | OneNET 平台分配的产品 ID，不是产品显示名称 |
| 产品密码 | OneNET 产品级访问密钥，通常是 Base64 格式字符串 |
| `et` 时间戳 | TOKEN 的过期时间，使用 Unix 秒级时间戳 |

默认 `et` 为：

```text
7956886942
```

对应北京时间：

```text
2222-02-22 22:22:22
```

如果输入框留空，工具会自动使用该默认值。实际使用时也可以替换为自己的过期时间。

## 使用方法

### 方式一：直接运行 Windows EXE

下载发布页面中的 `OneNET_Token_Generator.exe`，双击运行即可。

1. 输入 OneNET 产品 ID。
2. 输入产品密码。
3. 根据需要修改 `et`，或保留默认值。
4. 点击“生成 TOKEN”。
5. 点击“复制 TOKEN”，将结果粘贴到 MQTT 密码等鉴权位置。

EXE 为本地构建程序。如果没有进行数字签名，Windows 可能会显示“未知发布者”。

### 方式二：使用 Python 运行

运行环境：

- Python 3.8 或更高版本
- Windows、Linux 或 macOS
- Python 环境需要包含 Tkinter

克隆或下载项目后执行：

```bash
python OneNET_token_generator.py
```

Windows 官方 Python 安装包通常已经包含 Tkinter，无需额外安装。

## 适用范围

当前版本用于 OneNET 产品级鉴权，也就是“一型一密”场景：

```text
res=products/{产品ID}
```

当前固定参数为：

| 参数 | 当前值 |
| --- | --- |
| `version` | `2018-10-31` |
| `method` | `md5` |
| `res` | `products/{产品ID}` |

本工具当前不生成以下设备级资源的 TOKEN：

```text
products/{产品ID}/devices/{设备名称}
```

## TOKEN 生成原理

工具按照 OneNET Token 算法完成以下计算。

首先构造待签名字符串：

```text
StringForSignature = et + "\n" + method + "\n" + res + "\n" + version
```

当前实际结构为：

```text
{et}
md5
products/{产品ID}
2018-10-31
```

然后执行签名：

```text
sign = Base64(
    HMAC-MD5(
        Base64Decode(产品密码),
        UTF-8(StringForSignature)
    )
)
```

最后对参数值进行 URL 编码并组装：

```text
version=2018-10-31&res=products%2F{产品ID}&et={et}&method=md5&sign={签名}
```

## 打包 Windows EXE

项目可以使用 PyInstaller 打包为单文件 GUI 程序。

安装 PyInstaller：

```bash
python -m pip install pyinstaller
```

在项目目录中执行：

```bash
pyinstaller --noconfirm --clean --onefile --windowed ^
  --name OneNET_Token_Generator OneNET_token_generator.py
```

PowerShell 或 Linux/macOS 终端可以写成一行：

```bash
pyinstaller --noconfirm --clean --onefile --windowed --name OneNET_Token_Generator OneNET_token_generator.py
```

生成的程序位于：

```text
dist/OneNET_Token_Generator.exe
```

## 安全说明

- 产品密码属于敏感凭据，请勿提交到公开仓库、截图或日志中。
- 本工具在本地计算 TOKEN，不包含网络请求。
- TOKEN 在 `et` 指定的时间前有效。过期时间设置得越远，泄露后的有效期也越长。
- 面向正式业务使用时，建议根据实际连接周期设置合理的过期时间。
- 请从可信来源获取程序，并在发布 EXE 时提供 SHA-256 校验值。

## 常见问题

### 应该填写产品名称还是产品 ID？

填写 OneNET 平台分配的产品 ID，不要填写自定义的产品显示名称。

### 为什么提示“产品密码不是有效的 Base64 字符串”？

请确认填写的是完整的产品密码，并检查是否遗漏末尾的 `=`、误加空格或复制了换行。

### 为什么生成了 TOKEN 但平台仍然拒绝鉴权？

可以依次检查：

1. 产品 ID 与产品密码是否属于同一个产品。
2. 使用的是否为产品级密钥。
3. `et` 是否为秒级 Unix 时间戳，并且尚未过期。
4. MQTT 用户名、客户端 ID 和接入域名是否符合对应产品的接入要求。
5. 当前业务是否需要设备级鉴权，而不是本工具提供的产品级鉴权。

### 修改 `et` 后为什么签名也发生了变化？

`et` 是待签名字符串的一部分。任何 `et` 变化都会产生不同的 `sign`，这是正常现象。

## 项目文件

```text
OneNET_token_generator/
├── OneNET_token_generator.py   # GUI 与 TOKEN 生成逻辑
└── README.md                   # 项目说明
```

## 参考文档

- [OneNET Token 算法](https://open.iot.10086.cn/doc/aiot/fuse/detail/1486)
- [OneNET 消息队列访问鉴权](https://open.iot.10086.cn/doc/mq/book/develop-manual/auth.html)

## 免责声明

本项目是便于开发和调试的非官方工具，与中国移动 OneNET 官方无隶属关系。
使用前请结合 OneNET 最新官方文档核对鉴权规则，并自行评估凭据保存和 TOKEN 有效期带来的安全风险。
