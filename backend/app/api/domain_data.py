"""
模块名称：domain_data.py
所属层级：接口层（api）
功能说明：把领域层的事实导出给前端，保证前后端指向同一份定义。

导出内容只包含状态表与流程单元；临床分支规则已由 v0.3 契约单一维护。
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.dependencies import get_current_user
from app.domain.states import FLOW_UNITS, STATE_NAMES
from app.models.user import User

router = APIRouter(prefix="/domain", tags=["领域数据（供前端渲染）"])


class StateOut(BaseModel):
    """状态定义。code 仅用于前端路由，不得展示给医生。"""

    code: str
    name: str


class FlowUnitOut(BaseModel):
    """流程单元定义（侧边导航用）。"""

    key: str
    index: int
    label: str
    states: list[str]


@router.get("/states", response_model=list[StateOut])
def list_states(_current_user: User = Depends(get_current_user)) -> list[StateOut]:
    """返回全部状态代码与中文名称。"""
    return [StateOut(code=code, name=STATE_NAMES[code]) for code in STATE_NAMES]


@router.get("/flow-units", response_model=list[FlowUnitOut])
def list_flow_units(_current_user: User = Depends(get_current_user)) -> list[FlowUnitOut]:
    """返回流程单元定义。"""
    return [
        FlowUnitOut(key=str(unit["key"]), index=int(unit["index"]), label=str(unit["label"]), states=[str(s) for s in unit["states"]])  # type: ignore[arg-type]
        for unit in FLOW_UNITS
    ]
