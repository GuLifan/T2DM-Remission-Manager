# ETMMS v1.0-Alpha · 后端

Python 3.13 + FastAPI + SQLAlchemy 2.0 + Alembic + SQLite（WAL）。应用源码、迁移与隔离回归测试均在本目录。

## 开发与测试

```bash
cd backend
uv sync --frozen
uv run --no-sync pytest
```

数据目录、管理员初始化等运行参数见 `backend/.env.example`。首次启动会自动执行迁移；升级前请按完整替换流程做一致性备份。

## 兼容标识

临床契约 `v0.3`、输入资料 `v0.4` 与数据库 head `d04data001` 属于既有数据的兼容层，不随应用版本 `v1.0-Alpha` 改变。
