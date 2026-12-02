# AI Token Monitor

本地 AI 平台余额与 Token 消耗监控面板，提供 Flask 本地代理服务以解决浏览器端直接查询 API 余额的跨域（CORS）限制。

## 功能概览

- **本地 Web 面板**：通过 Flask 提供前端界面（`templates/index.html`）与本地代理接口，运行于 `http://localhost:5678`。
- **多平台余额与状态查询**：
  - **DeepSeek**（`/api/deepseek/balance`）：查询可用状态、总余额、赠送余额与充值余额。
  - **小米 MiMo**（`/api/mimo/balance`）：支持普通 `sk-` 余额查询与 `tp-` Token Plan 密钥有效性校验。
- **扩展采集能力**：包含 `scraper/`（`deepseek.py`、`mimo.py`）及浏览器用户脚本 `userscript/token-monitor-sync.user.js`。
- **本地配置隔离**：API Key 保存在本地 `config.json`（已被 `.gitignore` 忽略），接口仅返回脱敏前缀。

## 目录结构

| 路径 | 说明 |
| :--- | :--- |
| `app.py` | Flask 本地代理与后端接口（默认监听 `5678` 端口） |
| `templates/index.html` | 监控面板前端页面 |
| `scraper/` | 平台抓取与状态解析模块 |
| `userscript/` | 浏览器同步油猴脚本 |
| `requirements.txt` | Python 依赖（`flask`、`requests`） |

## 快速启动

```bash
pip install -r requirements.txt
python3 app.py
# 启动后访问 http://localhost:5678
```
