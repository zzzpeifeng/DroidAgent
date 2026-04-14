from __future__ import annotations

import time
from typing import Any, Dict, Optional, Tuple

from core.device import AndroidDevice


def _parse_bounds_center(bounds: str) -> Optional[Tuple[int, int]]:
    """
    将 Android bounds 字符串（如 "[0,100][1080,300]"）转换为中心点坐标。

    参数:
        bounds: Android UI 元素的边界字符串，格式为 "[x1,y1][x2,y2]"

    返回:
        中心点坐标元组 (x, y)，如果解析失败则返回 None
    """
    import re

    match = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds or "")
    if not match:
        return None

    x1, y1, x2, y2 = map(int, match.groups())
    return (x1 + x2) // 2, (y1 + y2) // 2


def _get_resource_id(params: Dict[str, Any]) -> Optional[str]:
    """
    规范化 LLM 输出中可能的 resource id 键名。
    
    某些模型会输出 "resource-id"（短横线格式）或 "resourceId"（驼峰格式），
    此函数统一处理这些不同的命名方式。

    参数:
        params: 包含操作参数的字典

    返回:
        资源 ID 字符串，如果未找到则返回 None
    """
    for key in ("resource_id", "resource-id", "resourceId"):
        value = params.get(key)
        if value:
            return str(value)
    return None


def execute_action(device: AndroidDevice, action: Dict[str, Any]) -> bool:
    """
    执行指定的 Android UI 自动化操作。
    
    根据 action 字典中的 type 字段，调用相应的处理器执行具体操作，
    包括点击、输入、滑动、等待、返回等。

    参数:
        device: Android 设备实例，用于执行实际操作
        action: 包含操作类型和参数的字典，格式为 {"type": "...", "params": {...}}

    返回:
        操作是否成功执行
    """
    action_type = (action.get("type") or "").upper()
    params = action.get("params", {}) or {}

    def handle_click_text() -> bool:
        """
        通过文本内容点击 UI 元素。
        
        在屏幕上查找包含指定文本的元素并点击。

        返回:
            是否成功找到并点击了元素
        """
        text = params.get("text")
        if not text:
            return False
        return device.safe_click(text=text)

    def handle_click_id() -> bool:
        """
        通过资源 ID 点击 UI 元素。
        
        使用 Android 元素的 resource-id 属性定位并点击元素。

        返回:
            是否成功找到并点击了元素
        """
        resource_id = _get_resource_id(params)
        if not resource_id:
            return False
        return device.safe_click(resource_id=resource_id)

    def handle_click_bounds() -> bool:
        """
        通过坐标范围点击 UI 元素。
        
        解析 bounds 字符串获取元素边界，计算中心点坐标后点击。

        返回:
            是否成功解析坐标并执行点击
        """
        center = _parse_bounds_center(params.get("bounds", ""))
        if not center:
            return False
        device.d.click(center[0], center[1])
        time.sleep(1)
        return True

    def handle_input_text() -> bool:
        """
        在输入框中输入文本。
        
        可以通过 resource-id 或文本内容定位输入框，然后输入指定值。

        返回:
            是否成功定位输入框并完成输入
        """
        value = params.get("value", "")
        resource_id = _get_resource_id(params)
        if resource_id:
            return device.safe_input(value=value, resource_id=resource_id)
        text = params.get("text")
        if text:
            return device.safe_input(value=value, text=text)
        return False

    def handle_swipe() -> bool:
        """
        执行屏幕滑动操作。
        
        从起点坐标滑动到终点坐标，支持自定义滑动时长。
        默认从屏幕下方滑向上方，实现向上滚动效果。

        返回:
            始终返回 True 表示滑动操作已执行
        """
        device.d.swipe(
            params.get("x1", 500),
            params.get("y1", 1600),
            params.get("x2", 500),
            params.get("y2", 400),
            params.get("duration", 0.2),
        )
        time.sleep(1)
        return True

    def handle_wait() -> bool:
        """
        等待指定的秒数。
        
        用于在操作之间添加延迟，等待页面加载或动画完成。

        返回:
            始终返回 True 表示等待已完成
        """
        time.sleep(float(params.get("seconds", 1)))
        return True

    def handle_back() -> bool:
        """
        按下 Android 返回键。
        
        模拟用户按下设备的物理或虚拟返回按钮。

        返回:
            始终返回 True 表示返回键已按下
        """
        device.d.press("back")
        time.sleep(1)
        return True

    handlers = {
        "CLICK_TEXT": handle_click_text,
        "CLICK_ID": handle_click_id,
        "CLICK_BOUNDS": handle_click_bounds,
        "INPUT_TEXT": handle_input_text,
        "SWIPE": handle_swipe,
        "WAIT": handle_wait,
        "BACK": handle_back,
        "FINISH": lambda: True,
    }

    handler = handlers.get(action_type)
    if not handler:
        return False
    return handler()

