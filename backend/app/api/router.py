"""
模块名称：router.py
所属层级：接口层（api）
功能说明：汇总注册全部业务路由（统一 /api 前缀）。

临床流程只保留 v0.3 契约一套接口；历史多套流程接口已下线。
"""

from __future__ import annotations

from fastapi import APIRouter

from app.api import (
    auth,
    clinical_v03,
    clinical_v04,
    demo,
    domain_data,
    evidence,
    patients,
    reference_data,
    test_support,
)

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
# 登录前注册页也要读取科室字典，因此参考数据接口不要求登录
api_router.include_router(reference_data.router)
api_router.include_router(patients.router)
# 领域数据：状态与流程单元（供前端渲染，避免前后端各写一套）
api_router.include_router(domain_data.router)
# 医学依据：全局只读资料，要求登录但不受患者责任归属限制
api_router.include_router(evidence.router)
# 测试支持：默认关闭，后端内部执行测试模式/账号/患者三重守卫
api_router.include_router(test_support.router)
# 临床流程：v0.3 契约写入 + v0.4 资料读取/补正
api_router.include_router(clinical_v03.router)
api_router.include_router(clinical_v04.router)
api_router.include_router(demo.router)
