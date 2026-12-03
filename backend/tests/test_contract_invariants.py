"""临床契约不变量：单一转移真源、状态无死路、非法转移被拒绝。

原「旧状态机 / 旧流程服务」专项测试随旧流程下线而删除，本文件保留其中
最关键的领域不变量，确保契约表本身不会被改坏。
"""

from __future__ import annotations

import pytest

from app.core.exceptions import BusinessRuleError
from app.domain import clinical_v03
from app.domain.states import ALL_STATES, ST99


def test_atomic_and_supplemental_counts_are_locked() -> None:
    assert len(clinical_v03.ATOMIC_TRANSITIONS) == 51
    assert len(clinical_v03.SUPPLEMENTAL_TRANSITIONS) == 7
    assert len(clinical_v03.TRANSITIONS_BY_ID) == 58


def test_every_transition_uses_known_states() -> None:
    for item in clinical_v03.TRANSITIONS_BY_ID.values():
        assert item.source in ALL_STATES, item.id
        assert item.target in ALL_STATES, item.id


def test_every_non_terminal_state_has_an_exit() -> None:
    sources = {item.source for item in clinical_v03.TRANSITIONS_BY_ID.values()}
    dead_ends = [state for state in ALL_STATES if state != ST99 and state not in sources]
    assert dead_ends == []


def test_only_system_calculations_may_skip_doctor_confirmation() -> None:
    """系统只算不判：无医生确认的转移必须只有观察计时/提示/客观核对/随访生成。"""
    system_only = {item.id for item in clinical_v03.TRANSITIONS_BY_ID.values() if not item.doctor_required}
    assert system_only == {"T22", "T23", "T24", "T34", "T44"}


def test_supplemental_transitions_require_doctor() -> None:
    assert all(item.doctor_required for item in clinical_v03.SUPPLEMENTAL_TRANSITIONS)


def test_unknown_or_mismatched_transition_is_rejected() -> None:
    with pytest.raises(BusinessRuleError):
        clinical_v03.require_transition("T01", "ST20", "ST20")
    with pytest.raises(BusinessRuleError):
        clinical_v03.require_transition("NOT-A-TRANSITION", "ST10", "ST20")


def test_contract_carries_workbook_provenance() -> None:
    assert len(clinical_v03.SOURCE_SHA256) == 64
    rows = {item.id: item.excel_row for item in clinical_v03.ATOMIC_TRANSITIONS}
    assert rows["T01"] is not None and len(set(rows.values())) == 51
