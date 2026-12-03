"""临床输入模型共用的字段校验助手。"""

from __future__ import annotations

EXCLUSIVE_MULTISELECT_VALUES = {"无", "未见", "未使用", "不适用", "无明确诉求"}


def _reject_exclusive_multiselect_conflict(values: list[str]) -> list[str]:
    """拒绝“无/不适用”等排他项与具体结论并存。"""
    exclusive = EXCLUSIVE_MULTISELECT_VALUES.intersection(values)
    if exclusive and len(set(values)) > 1:
        raise ValueError(f"排他选项“{next(iter(exclusive))}”不能与其他选项同时选择。")
    return values
