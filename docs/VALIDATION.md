# Validation — 0.4.4 / 验证范围

Local engineering validation for ETMMS 0.4.4:

- Backend: **392 passed** (pytest, isolated SQLite and synthetic data).
- Frontend: **60 passed** (vitest), `oxlint` 0 errors / 0 warnings, `tsc -b` and `vite build` succeed.
- Startup: `/api/health` returns `{"status":"ok","version":"0.4.4"}`; SPA fallback and login page load.
- Version cleanup: product source contains no legacy `0.4.3 / 0.4.2 / 0.4.1` identifiers. Compatibility keys `clinical_contract=v0.3`, `input_schema=v0.4` and database head `d04data001` are intentionally preserved.
- Single-track check: legacy v1.0 six-unit API, old transition table and duplicated frontend flow pages are removed; the v0.3 contract invariant tests (51 atomic + 7 supplemental transitions, no dead-end states, illegal transition rejection) pass.

ETMMS 0.4.4 本地工程验证：

- 后端：**392 passed**（pytest，隔离 SQLite 与模拟资料）。
- 前端：**60 passed**（vitest），`oxlint` 0 错误 0 警告，`tsc -b` 与 `vite build` 通过。
- 启动：`/api/health` 返回 `{"status":"ok","version":"0.4.4"}`；SPA 回退与登录页可加载。
- 版本清理：产品源码中不再出现旧的 `0.4.3 / 0.4.2 / 0.4.1` 标识；兼容标识 `clinical_contract=v0.3`、`input_schema=v0.4` 与数据库 head `d04data001` 按设计保留。
- 单轨检查：旧 v1.0 六单元接口、旧转移表和重复的前端流程页面已删除；v0.3 契约不变量测试（51 条原始 + 7 条补充转移、无死路状态、非法转移拒绝）通过。

Compared with 0.4.3, the backend total decreased because dedicated tests for the retired dual-track implementation were removed; the remaining 392 cases cover current clinical rules, permissions, dates, evidence, migrations, deployment replacement and the single-track contract invariants. These are current totals, not sums of historical runs.

相对 0.4.3，后端用例总数下降是因为旧双轨实现的专项测试已随旧代码退役；保留的 392 项覆盖当前临床规则、权限、日期、医学依据、迁移、完整替换与单轨契约不变量。这里是本次总数，不与历史次数累加。

Lifan reports that 0.4.3 currently runs normally on Sealos; the 0.4.4 complete replacement uses the same runtime topology and requires no database migration. Windows-local tests do not independently establish Linux process behavior, gateway capacity, Devbox restart persistence, comprehensive device coverage or clinician acceptance.

Lifan已确认0.4.3当前在Sealos正常运行；0.4.4完整替换沿用同一运行拓扑且不需要数据库迁移。Windows本地验证不能独立证明Linux进程行为、网关容量、Devbox重启持久化、全部设备兼容或临床医师验收。

Validation scope explicitly excludes: capacity limits, cloud restart persistence, HTTPS gateway behavior, regulatory compliance, clinician acceptance, and behavior of any legacy v1.0 patient data. See [security boundaries](../SECURITY.md).

验证范围明确不包含：容量极限、云端重启持久化、HTTPS网关行为、监管合规、临床医师验收，以及旧 v1.0 患者数据的行为。详见[安全边界](../SECURITY.md)。
