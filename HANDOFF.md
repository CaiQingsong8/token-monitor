# token-monitor 交接

- 运行入口与依赖见 `README.md`。登录或 Cookie 相关问题从本机授权环境复核。

## Google Drive 项目镜像

- Drive 镜像范围见 `.github/gdrive-files.txt`，仅包含明确列出的接力资料。以独立空目录预演，配置本仓库的 `RCLONE_CONF` 和 `GDRIVE_FOLDER_ID` 后先手动运行 `dry_run=true`，核对后再实跑并设置 `GDRIVE_SYNC_ENABLED=true`。以目标 `source-commit.txt` 与 Git SHA 回读为验收。现阶段本地配置就绪，待发布及配置验证。
