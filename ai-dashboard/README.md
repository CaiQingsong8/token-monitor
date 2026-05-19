# AI Token Dashboard

本地 Web 页面，查看 DeepSeek 和 Xiaomi MiMo 的 token 余额。
API Key 保存在本地 config.json，一次配置永久生效。

## 快速启动

```bash
# 1. 安装依赖（仅首次）
pip install -r requirements.txt

# 2. 启动服务
python app.py

# 3. 浏览器访问
http://localhost:5678
```

## 说明

- API Key 存储在本地 `config.json`，不上传任何服务器
- DeepSeek 余额接口：`https://api.deepseek.com/user/balance`（官方支持）
- MiMo 余额接口：`https://platform.xiaomimimo.com/api/v1/user/balance`（平台暂未公开文档）
- 每日 token 明细 / 缓存命中率目前两个平台均未提供公开 API，需登录控制台查看

## 控制台链接

- DeepSeek 用量明细：https://platform.deepseek.com/usage
- MiMo 套餐管理：https://platform.xiaomimimo.com/console/plan-manage
