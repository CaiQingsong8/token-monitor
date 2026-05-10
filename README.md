# Token 消耗监控

实时监控 mimo 和 deepseek 的 Token 使用量和余额。

![GitHub](https://img.shields.io/badge/GitHub-CaiQingsong8-blue)
![Python](https://img.shields.io/badge/Python-3.x-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 功能

- **mimo**: 实时显示 Token 使用量（总额度、已使用、剩余、使用率）
- **deepseek**: 实时显示账户余额（总余额、已充值、赠送）
- 每 60 秒自动刷新
- 简洁美观的单页界面
- 支持多种配置方式（页面输入 / 浏览器脚本）

## 快速开始

### 方式一：页面配置（推荐）

```bash
# 1. 克隆项目
git clone https://github.com/CaiQingsong8/token-monitor.git
cd token-monitor

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务
python app.py
```

访问 http://localhost:5001 ，在页面底部配置 API Key 和 Cookie。

### 方式二：配置文件

```bash
# 1. 复制配置文件
cp config/deepseek.example.json config/deepseek.json

# 2. 编辑配置文件，填入 API Key
# config/deepseek.json
{
  "api_key": "sk-your-api-key-here"
}

# 3. 启动服务
python app.py
```

## 配置说明

### deepseek API Key

1. 访问 https://platform.deepseek.com/api_keys
2. 登录或注册账号
3. 点击 "Create new secret key" 创建密钥
4. 复制 API Key（以 `sk-` 开头）
5. 在页面底部输入并点击"设置"

### mimo Cookie

**方式1：Copy as curl（推荐）**

1. 打开 https://platform.xiaomimimo.com/console/plan-manage 并登录
2. 按 `F12` 打开 Chrome 开发者工具
3. 点击 **Network**（网络）标签
4. 在筛选框输入 `usage` 过滤请求
5. 刷新页面，右键点击 `usage` 请求
6. 选择 **Copy** → **Copy as curl**
7. 粘贴整条命令到页面输入框，点击"设置"

**方式2：Tampermonkey 自动同步**

1. 安装 [Tampermonkey](https://www.tampermonkey.net/) 浏览器扩展
2. 安装 `userscript/token-monitor-sync.user.js` 脚本
3. 访问 mimo 控制台，脚本会自动同步 Cookie

## 技术栈

- 后端: Flask
- 前端: HTML / CSS / JavaScript
- 数据获取: requests

## 项目结构

```
token-monitor/
├── app.py                  # Flask 主应用
├── requirements.txt        # Python 依赖
├── run.sh                  # 启动脚本
├── config/                 # 配置文件
│   ├── deepseek.example.json
│   └── sync.json
├── cookies/                # Cookie 存储（不上传）
├── scraper/                # 爬虫模块
│   ├── mimo.py
│   └── deepseek.py
├── userscript/             # Tampermonkey 脚本
│   └── token-monitor-sync.user.js
├── templates/              # HTML 模板
│   └── index.html
└── docs/                   # GitHub Pages
    └── index.html
```

## 一键部署

```bash
git clone https://github.com/CaiQingsong8/token-monitor.git && cd token-monitor && pip install -r requirements.txt && python app.py
```

## 注意事项

- `config/deepseek.json` 和 `cookies/` 包含敏感信息，已添加到 `.gitignore`
- mimo Cookie 会过期，需要定期更新
- deepseek API Key 是永久的，无需频繁更换

## License

MIT
