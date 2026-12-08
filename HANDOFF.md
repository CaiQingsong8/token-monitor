# token-monitor 交接

- 运行入口与依赖见 `README.md`。登录或 Cookie 相关问题从本机授权环境复核。

## Google Drive 项目镜像

- Drive 镜像范围见 `.github/gdrive-files.txt`，仅包含明确列出的接力资料。以独立空目录预演，配置本仓库的 `RCLONE_CONF` 和 `GDRIVE_FOLDER_ID` 后先手动运行 `dry_run=true`，核对后再实跑并设置 `GDRIVE_SYNC_ENABLED=true`。以目标 `source-commit.txt` 与 Git SHA 回读为验收。工作流已发布，目标 [Drive 目录](https://drive.google.com/drive/folders/1sB_mGPIlPuceUyWuQencXiSzMT5FMYuj) 已建立并绑定。OAuth 授权未配置，尚未首次实跑或启用定时。
