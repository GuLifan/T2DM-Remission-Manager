"""
模块名称：main.py
所属层级：应用装配层（app）
功能说明：创建 FastAPI 应用、注册异常处理器、启动时执行数据库迁移、暴露健康检查。
          路由按流程单元拆分在 app/api/ 下；本文件保持"只装配、不写业务"。

主要对象：
    - app：FastAPI 应用实例。
    - lifespan()：启动/关闭钩子（建目录、跑迁移、写启动日志）。

"""

from __future__ import annotations

import logging
import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app import __version__
from app.api.router import api_router
from app.config import get_settings
from app.core.demo_guard import guard
from app.core.exceptions import EtmmsError
from app.core.logging import configure_logging
from app.repository.migrations import run_migrations

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """应用生命周期钩子。

    启动时：配置日志 → 建数据目录 → 执行迁移（首次运行自动建库）。
    关闭时：仅记录日志（SQLite 连接由会话依赖自动归还）。
    """
    settings = get_settings()
    configure_logging(settings.log_level)
    settings.ensure_dirs()
    # 启动即迁移：保证便携版首次双击即可用，无需手工执行命令
    run_migrations()
    logger.info("ETMMS 后端启动完成：版本 %s，数据目录 %s", __version__, settings.data_dir)
    yield
    logger.info("ETMMS 后端已停止。")


app = FastAPI(
    title="早期2型糖尿病缓解管理软件（ETMMS）",
    version=__version__,
    description="门诊医生使用的 2 型糖尿病缓解管理流程工具：系统负责计算与提醒，医生负责医学决定。",
    lifespan=lifespan,
    docs_url=None if get_settings().demo_mode else "/docs",
    redoc_url=None if get_settings().demo_mode else "/redoc",
    openapi_url=None if get_settings().demo_mode else "/openapi.json",
)
app.middleware("http")(guard)

# 注册业务路由
app.include_router(api_router)


# 字段中文名：把校验错误定位到医生能理解的字段，而不是暴露字段代码。
_FIELD_LABELS = {
    "f001_t2dm_established": "成人T2DM判断", "f002_acute_unsafe": "急性不安全", "f003_type_doubt": "分型疑点",
    "f004_treatment_context_sufficient": "治疗背景充分", "f005_refused": "患者拒绝", "f011_hold_reasons": "暂缓原因",
    "f012_pre_tasks": "前置任务", "f018_weight": "体重", "f019_height": "身高", "f016_medications": "药物方案",
    "f023_constraints": "管理约束", "f024_willing": "参与意愿", "f025_review_accept": "复评接受", "f026_start": "启动决定",
    "f013_diagnosis_basis": "诊断依据", "f027_stage": "管理阶段", "f028_stage_goal": "阶段目标",
    "f029_interventions": "干预组合", "f030_safety_issues": "安全问题", "f031_stage_indicator": "阶段指标",
    "f032_treatment_changes": "治疗变化", "f033_executable": "可执行性", "f034_action": "复评动作",
    "f035_stop_last_med": "停用最后一种药", "f036_stop_date": "实际停药日", "f037_reason": "重新用药原因",
    "f041_diagnosis_credible": "既往诊断可信", "f042_drug_free_3m": "停药满3个月", "f043_hba1c_reliable": "HbA1c可靠性",
    "f044_fpg": "空腹血糖", "f045_ea1c": "估算HbA1c", "f046_independent_review": "替代指标独立复核",
    "f048_confirm": "缓解决定", "f049_glucose": "血糖摘要", "f049_test_date": "检测日期", "f050_med_status": "用药状态",
    "f051_risk_triggers": "风险线索", "f053_has_drug": "当前是否有降糖药", "f054_purpose": "用药目的",
    "f055_glucose_state": "血糖判定", "f057_actual_stop": "停药执行状态", "f058_examination": "判定检查",
    "f058_examination_id": "判定检查", "f059_completeness": "资料完整性", "f060_non_diabetic_on_treatment": "治疗下血糖状态",
    "f061_conclusion": "医生结论", "f062_target_stage": "后续阶段", "f063_applicable_interventions": "适用干预",
    "f014_hba1c": "HbA1c", "f015_recent_glucose": "近期血糖", "f015_test_date": "近期血糖日期",
    "request_id": "请求标识", "expected_revision": "资料版本", "transition_id": "返回方向", "reason": "原因",
    "evidence_summary": "依据摘要", "doctor_confirmed": "医生确认", "input_schema_version": "资料版本",
    "clinical_contract_version": "流程版本", "examination_ids": "检查选择", "examination_id": "检查",
    "measurement_id": "测量记录", "regimen_source_id": "药物方案来源", "medication_review_complete": "方案核对",
    "medication_reconciliation_confirmed": "历史核对", "no_current_medications_confirmed": "当前无药确认",
    "removed_medication_ids": "移除药物", "current_medication_confirmation": "用药核对结论",
    "f016_no_medication_confirmed": "当前无药确认", "planned_stop_date": "计划停药日",
    "risk_increase_confirmed": "风险上升确认", "remission_termination_confirmed": "缓解终止确认",
}

# Pydantic 英文错误类型到医生可读说明的映射。
_VALIDATION_MESSAGES = {
    "missing": "未填写", "string_too_short": "内容过短", "string_too_long": "内容过长",
    "literal_error": "选择不在允许范围，请重新选择", "enum": "选择不在允许范围，请重新选择",
    "bool_type": "请选择是或否", "int_type": "请填写整数", "int_parsing": "请填写整数",
    "float_type": "请填写数字", "float_parsing": "请填写数字", "string_type": "请填写文本",
    "list_type": "请选择选项", "date_type": "请填写日期", "date_parsing": "日期格式不正确",
    "date_from_datetime_parsing": "日期格式不正确", "date_from_datetime_invalid": "日期无效",
    "greater_than": "数值过小", "greater_than_equal": "数值小于允许范围",
    "less_than": "数值过大", "less_than_equal": "数值大于允许范围",
    "extra_forbidden": "包含未允许的字段", "value_error": "填写内容不合法",
    "too_short": "选择或内容过少", "too_long": "选择或内容过多",
}


def _validation_message(error: dict) -> str:
    """把一条 Pydantic 错误转成医生可读的中文提示；不反射原始请求内容。"""
    raw = str(error.get("msg", "")).removeprefix("Value error, ")
    if re.search(r"[\u4e00-\u9fff]", raw):
        return raw
    field = next((part for part in reversed(error.get("loc", ())) if isinstance(part, str) and part not in {"body", "query", "path"}), "")
    label = _FIELD_LABELS.get(field, "")
    reason = _VALIDATION_MESSAGES.get(str(error.get("type", "")), "请核对本次填写")
    return f"{label}{reason}" if label else reason


@app.exception_handler(RequestValidationError)
async def _handle_input_validation(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """返回医生可读的核对提示，不反射含密码/邀请码的原始请求载荷。"""
    messages = [message for message in (_validation_message(error) for error in exc.errors()) if message]
    detail = "；".join(dict.fromkeys(messages)) or "请核对必填项、日期、数值范围及本次选择后重试。"
    return JSONResponse(status_code=422, content={"detail": detail, "code": "INPUT_INVALID"})


@app.exception_handler(IntegrityError)
async def _handle_unique_conflict(_request: Request, _exc: IntegrityError) -> JSONResponse:
    """并发重复注册等由数据库约束兜底；会话关闭回滚，不向公网暴露 SQL。"""
    return JSONResponse(status_code=409, content={"detail": "记录已存在或已被其他请求更新，请刷新后重试。"})


@app.exception_handler(EtmmsError)
async def _handle_etmms_error(_request: Request, exc: EtmmsError) -> JSONResponse:
    """把业务异常转换为统一响应。

    为什么这样做：前台只应看到医生可读的自然语言（detail），
    错误码（code）只用于开发者排查。
    """
    return JSONResponse(status_code=exc.status_code, content=exc.to_payload())


@app.get("/api/health", tags=["系统"])
def health() -> dict[str, str]:
    """健康检查：供启动脚本与打包后的启动器探测后端是否就绪。"""
    return {"status": "ok", "version": __version__}


@app.exception_handler(StaleDataError)
async def _handle_concurrent_patient_write(_request: Request, _exc: StaleDataError) -> JSONResponse:
    """档案/管理员更正等非临床写入也受版本锁保护，不向医生暴露堆栈。"""
    return JSONResponse(status_code=409, content={"detail": "患者资料已更新，请刷新后重新核对。", "code": "STALE_PATIENT"})


# ===== 前端静态资源（开发态 frontend/dist，打包态 app/static）=====
_STATIC_DIR = get_settings().frontend_dist_dir
if (_STATIC_DIR / "index.html").exists():
    # 构建产物中的静态资源（js/css）走 /assets 前缀
    app.mount("/assets", StaticFiles(directory=_STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa_fallback(full_path: str) -> FileResponse:
        """单页应用回退路由。

        为什么需要：前端使用 BrowserRouter，刷新任意前端路由（如 /patients/1）
        时请求会打到后端，必须返回 index.html 由前端接管路由。
        该路由注册在最后，因此 /api/** 与 /docs 等更具体的路由优先匹配。
        """
        if full_path.startswith("api/") or full_path in {"docs", "redoc", "openapi.json"}:
            raise HTTPException(status_code=404, detail="未找到该入口。")
        return FileResponse(_STATIC_DIR / "index.html")
