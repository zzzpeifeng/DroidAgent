from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional


def _is_true(value: Optional[str]) -> bool:
    """
    判断字符串值是否为 "true"。

    参数:
        value: 需要判断的字符串值

    返回:
        如果值为 "true"（不区分大小写）则返回 True，否则返回 False
    """
    return str(value).lower() == "true"


def _has_meaningful_text(node: ET.Element) -> bool:
    """
    检查 UI 节点是否有有意义的文本内容。

    判断节点的 text 或 content-desc 属性是否包含非空文本。

    参数:
        node: XML 元素节点

    返回:
        如果节点有文本内容或内容描述则返回 True，否则返回 False
    """
    return bool(
        (node.attrib.get("text") or "").strip()
        or (node.attrib.get("content-desc") or "").strip()
    )


def _is_interactive(node: ET.Element) -> bool:
    """
    判断 UI 节点是否是可交互的。

    检查节点是否具有 clickable、scrollable 或 focusable 属性为 true。

    参数:
        node: XML 元素节点

    返回:
        如果节点可交互则返回 True，否则返回 False
    """
    attrs = node.attrib
    return any(
        [
            _is_true(attrs.get("clickable")),
            _is_true(attrs.get("scrollable")),
            _is_true(attrs.get("focusable")),
        ]
    )


def _build_simplified_node(node: ET.Element) -> Optional[Dict[str, Any]]:
    """
    递归地构建简化的 UI 树节点。

    保留关键属性：text、resource-id、content-desc、bounds。
    剪枝策略：删除既不可交互、也没有有意义文本、且没有有用子节点的冗余布局节点。

    参数:
        node: XML 元素节点

    返回:
        简化后的节点字典，如果节点无用则返回 None
    """
    simplified_children: List[Dict[str, Any]] = []
    for child in list(node):
        simplified_child = _build_simplified_node(child)
        if simplified_child is not None:
            simplified_children.append(simplified_child)

    keep_self = _is_interactive(node) or _has_meaningful_text(node)
    has_useful_child = bool(simplified_children)

    # 删除纯容器节点：既不可交互，也没有有用的文本后代
    if not keep_self and not has_useful_child:
        return None

    # 如果当前节点只是冗余容器但包含有用的子节点，
    # 通过返回带有子节点的虚拟分组节点来折叠它
    if not keep_self and has_useful_child:
        return {"children": simplified_children}

    output: Dict[str, Any] = {
        "text": (node.attrib.get("text") or "").strip(),
        "resource-id": (node.attrib.get("resource-id") or "").strip(),
        "content-desc": (node.attrib.get("content-desc") or "").strip(),
        "bounds": (node.attrib.get("bounds") or "").strip(),
    }

    # 移除空字段以减少 token 使用
    output = {k: v for k, v in output.items() if v}
    if simplified_children:
        output["children"] = simplified_children

    return output


def _flatten_group_nodes(nodes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    展平由冗余容器创建的虚拟分组节点。

    将只包含 children 键的分组节点展开，将其子节点提升到父级层级，
    使 UI 树结构更加扁平化。

    参数:
        nodes: 节点列表

    返回:
        展平后的节点列表
    """
    flattened: List[Dict[str, Any]] = []
    for node in nodes:
        if set(node.keys()) == {"children"}:
            flattened.extend(_flatten_group_nodes(node["children"]))
        else:
            if "children" in node:
                node["children"] = _flatten_group_nodes(node["children"])
            flattened.append(node)
    return flattened


def get_simplified_ui(xml_content: str) -> List[Dict[str, Any]]:
    """
    解析原始 Android XML 层级结构并返回简化的 UI 树。

    这是外部调用的主入口函数，负责将 dump_hierarchy 返回的完整 XML
    转换为精简的 UI 元素列表，以便发送给 AI Agent 进行分析。

    参数:
        xml_content: 从 dump_hierarchy 获取的原始 XML 字符串

    返回:
        简化的 UI 元素列表，每个元素包含 text、resource-id、content-desc、bounds 等关键属性

    异常:
        ValueError: 当 XML 内容格式无效时抛出
    """
    if not xml_content or not xml_content.strip():
        return []

    try:
        root = ET.fromstring(xml_content)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid XML content: {exc}") from exc

    simplified_root = _build_simplified_node(root)
    if simplified_root is None:
        return []

    # 始终返回列表格式以便于下游 prompt 组装
    if set(simplified_root.keys()) == {"children"}:
        return _flatten_group_nodes(simplified_root["children"])
    return _flatten_group_nodes([simplified_root])
