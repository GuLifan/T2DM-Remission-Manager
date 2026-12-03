# 0.4.4 single-track clinical workflow and UI defect repairs

Remove the legacy v1.0 six-unit clinical API, its services, domain transition/branch tables, old models, the duplicated frontend workflow pages, old flow API client and components; the approved v0.3 contract becomes the only clinical transition source. Repair UI defects: no preselected clinical conclusions, complete E4 confirmation summary, field focusing for invalid dates/inputs, recovery from failed post-save refresh, session draft persistence, accessibility semantics, localized validation messages and client-side internal navigation. Keep compatibility identifiers (clinical contract v0.3, input schema v0.4, database head d04data001) and add no migration. Application version is 0.4.4.

删除旧 v1.0 六单元临床接口、其服务、领域转移/分支表、旧模型，以及重复的前端流程页面、旧流程接口客户端与组件；经批准的 v0.3 契约成为唯一临床转移真源。修复界面缺陷：不再预填临床结论、补全 E4 确认摘要、日期/输入无效时的字段定位、保存后刷新失败的恢复、标签页内草稿持久化、可访问性语义、校验提示中文化与站内客户端导航。保留兼容标识（临床契约 v0.3、输入 v0.4、数据库 head d04data001），不新增迁移。应用版本为 0.4.4。

## Prior change records

# 0.4.3 complete distribution and workspace handover

Publish complete-tree replacement with private backup, runtime preservation and rollback; provide reproducible ZIP building and bilingual fresh-install/replacement guides. Retire incremental maintenance and its dedicated tests; preserve all clinical/security/component regressions and Git history. Local handover and approved delivery records remain ignored. Correct the unavailable frontend test-dependency tarball to the matching 10.4.2 release; application code and runtime dependencies are unchanged.

发布完整目录替换及备份/数据保留/回退工具、可复现打包和双语安装/替换说明。退役增量维护及专用测试，保留全部有效临床/权限/组件回归和Git历史。本地交接与已交付记录Git忽略。修正不可下载的前端测试依赖压缩包为匹配的10.4.2版本，不改变应用源码或运行依赖。

# Changelog

## 0.4.3 — 2026-10-21

Allow explicitly reviewed medication removal without deleting history or inferring discontinuation; restore upper-left administrator date controls; distinguish examination recording from E4 date eligibility; preserve centered actionable notices across form revisions. Supply a checksum-verified 0.4.2 file patch with private backup and code-only rollback. Clinical thresholds, ownership, one-worker topology and schema head are unchanged.

允许明确核对后从本次方案移除药物，保留历史且不推断停药；恢复管理员左上日期入口；区分检查录入与E4日期资格；居中结果跨表单刷新保留。提供0.4.2文件补丁、校验、私有备份及代码回退。临床阈值、归属、单worker及数据库head不变。

## 0.4.2 — 2026-10-21

Redeveloped public testing version for Sealos Cloud and a Linux container environment similar to Docker. Replaces the previous branch content while retaining Git history.

- Fix revision locking for same-value decisions and concurrent clinical updates.
- Bind requests to the verified browser identity and block stale drafts after identity/date changes.
- Enforce complete and consistent P05 medication plans and explicit reconciliation of conflicting historical facts.
- Carry forward other-intervention descriptions and avoid hidden-field validation for deferred plans.
- Require valid management constraints and show action-specific confirmation summaries.
- Support approved evidence import and authenticated original downloads, with private source originals supplied separately.
- Improve narrow-screen navigation, modal cancellation and keyboard focus behavior.
- Reject E5 detection dates later than the acting user's effective date, on both client and server.
- Keep doctor dates read-only; administrator maintenance changes that administrator's own date only.

Clinical contract v0.3, input schema v0.4 and database head d04data001 remain. Existing clinical history is preserved. Source publication excludes local records and private originals, supplies minimal public regression baselines, and uses a generic initial administrator display name.

The public-source publication pins Vite 8.3.3 to address editor-launch security advisories in the earlier development-tool lockfile. This changes the source rebuild toolchain; it does not rewrite the separately delivered Sealos ZIP or alter clinical rules.
