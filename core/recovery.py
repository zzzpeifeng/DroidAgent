from __future__ import annotations

from typing import Any, Dict, List


def _action_signature(activity: str, action: Dict[str, Any]) -> str:
    """
    生成操作的唯一签名标识。

    将 Activity 名称、操作类型和参数组合成一个字符串，用于后续环路检测。

    参数:
        activity: 当前 Android Activity 名称
        action: 操作字典，包含 type 和 params

    返回:
        格式为 "activity|ACTION_TYPE|params" 的签名字符串
    """
    action_type = (action.get("type") or "").upper()
    params = action.get("params", {}) or {}
    return f"{activity}|{action_type}|{params}"


def _detect_loop(history: List[Dict[str, Any]], next_activity: str, next_action: Dict[str, Any]) -> bool:
    """
    检测是否存在短周期振荡循环。

    通过分析最近的操作签名序列，识别两种常见的循环模式：
    1. A-B-A-B-A 模式的页面弹跳循环（在两个页面间反复跳转）
    2. 在同一 Activity 中重复执行相同的失败操作

    参数:
        history: 最近的操作历史记录列表
        next_activity: 即将执行操作的 Activity 名称
        next_action: 计划执行的下一步操作

    返回:
        如果检测到循环则返回 True，否则返回 False
    """
    signatures = [
        _action_signature(item.get("activity", "unknown"), item.get("action", {}))
        for item in history[-4:]
    ]
    signatures.append(_action_signature(next_activity, next_action))

    if len(signatures) < 5:
        return False

    # 模式 A-B-A-B-A 表示可能的页面弹跳循环
    a, b, c, d, e = signatures
    if a == c == e and b == d and a != b:
        return True

    # 在同一 Activity 中重复执行相同的失败操作
    if len(history) >= 2:
        last_two = history[-2:]
        if (
            all(not item.get("success", False) for item in last_two)
            and all(item.get("activity") == next_activity for item in last_two)
            and all(
                (item.get("action", {}).get("type", "").upper())
                == (next_action.get("type", "").upper())
                for item in last_two
            )
        ):
            return True

    return False


def maybe_override_action(
    history: List[Dict[str, Any]],
    activity: str,
    planned_action: Dict[str, Any],
) -> Dict[str, Any]:
    """
    根据恢复策略对计划的操作进行覆盖。

    这是环路检测和恢复机制的主入口函数。如果检测到循环模式，
    将强制将操作改为 BACK（返回），以打破循环并尝试恢复。

    参数:
        history: 操作历史记录列表
        activity: 当前 Activity 名称
        planned_action: AI 计划的下一步操作

    返回:
        如果未检测到循环，返回原计划操作；
        如果检测到循环，返回强制的 BACK 操作
    """
    if not _detect_loop(history, activity, planned_action):
        return planned_action

    return {"type": "BACK", "params": {}}

