# 私有医学依据 / Private evidence

本目录只分发路径与哈希清单（`manifest.json`），PDF 原件由维护者私下保存与配置，不进入源码仓库与分发包。

- 完整替换时保留现有原件与运行数据库中的检索索引，不需要重新导入。
- 主动建立新的依据库时，按清单放置原件，并在 `backend` 下执行 `uv run --no-sync python -m app.evidence_cli`。
- 本目录不得配置为免登录的静态资源；依据检索与原件下载均需登录。
