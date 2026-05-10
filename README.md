# AI平台Token消耗监控

本地Web应用，实时展示 mimo 和 deepseek 的token/余额使用情况。

## 功能

- **mimo**: 显示Token使用量（总Token、已使用、剩余、使用率）
- **deepseek**: 显示账户余额（总余额、已充值、赠送）
- 每60秒自动刷新
- 简洁单页界面
- 支持Tampermonkey脚本自动同步Cookie
- 首次使用只需输入API Key即可

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python app.py
```

访问 http://localhost:5001

### 3. 首次配置

启动后在页面底部：
- **deepseek**: 输入API Key，点击"设置"
- **mimo**: 安装Tampermonkey脚本后访问mimo网站自动同步

## 配置说明

### deepseek

1. 访问 https://platform.deepseek.com/api_keys
2. 创建或复制你的API Key
3. 在页面底部输入API Key并点击"设置"

或手动配置：
```bash
cp config/deepseek.example.json config/deepseek.json
```

编辑 `config/deepseek.json`，填入你的deepseek API Key：

```json
{
  "api_key": "sk-your-api-key-here"
}
```

### mimo

mimo使用Cookie认证，有两种方式：

**方式1：自动同步（推荐）**

1. 安装 [Tampermonkey](https://www.tampermonkey.net/) 浏览器扩展
2. 安装 `userscript/token-monitor-sync.user.js` 脚本
3. 访问 https://platform.xiaomimimo.com/console/plan-manage
4. 脚本会自动同步Cookie

**方式2：手动配置**

1. 访问 https://platform.xiaomimimo.com/console/plan-manage
2. 登录后，从浏览器开发者工具复制Cookie
3. 保存到 `cookies/mimo.json`

## 技术栈

- 后端: Flask
- 前端: HTML/CSS/JavaScript
- 数据获取: requests + BeautifulSoup

## 项目结构

```
token-monitor/
├── app.py              # Flask主应用
├── requirements.txt    # Python依赖
├── run.sh             # 启动脚本
├── config/            # 配置文件
│   ├── deepseek.example.json
│   └── sync.json      # 同步配置
├── cookies/           # Cookie存储（不上传）
├── scraper/           # 爬虫模块
│   ├── mimo.py
│   └── deepseek.py
├── userscript/        # Tampermonkey脚本
│   └── token-monitor-sync.user.js
├── static/            # 静态资源
│   ├── css/
│   └── js/
├── templates/         # HTML模板
│   └── index.html
└── docs/              # GitHub Pages
    └── index.html
```

## 注意事项

- `config/deepseek.json` 和 `cookies/` 包含敏感信息，已添加到 `.gitignore`
- Cookie会过期，需要定期更新
- API Key是永久的，无需频繁更换
- 首次使用只需在页面输入API Key即可，无需手动配置文件
