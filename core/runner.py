from __future__ import annotations

from typing import Any, Dict, List

from core.agent import DroidAgent
from core.device import AndroidDevice
from core.parser import get_simplified_ui
from core.action_executor import execute_action
from core.recovery import maybe_override_action
from utils.logger import log_step


class TaskRunner:
    def __init__(
            self,
            *,
            device: AndroidDevice,
            agent: DroidAgent,
            logger,
            max_history: int = 5,
    ) -> None:
        """
        初始化任务运行器。

        参数:
            device: Android 设备实例，用于执行实际操作
            agent: DroidAgent 实例，用于规划下一步操作
            logger: 日志记录器实例
            max_history: 保留的最大历史记录条数，默认为 5
        """
        self.device = device
        self.agent = agent
        self.logger = logger
        self.max_history = max_history
        self.history: List[Dict[str, Any]] = []

    def _collect_state(self) -> Dict[str, Any]:
        """
        收集当前设备状态信息。

        获取当前屏幕的 UI 层级结构并简化，同时获取当前 Activity 名称。

        返回:
            包含 activity（当前活动名称）和 simplified_ui（简化的 UI 树）的字典
        """
        xml_content = self.device.d.dump_hierarchy(compressed=False)
        current_activity = (
                self.device.d.app_current().get("activity")
                or self.device.d.app_current().get("package")
                or "unknown"
        )
        simplified_ui = get_simplified_ui(xml_content)
        return {
            "activity": current_activity,
            "simplified_ui": simplified_ui,
        }

    def _plan(self, user_goal: str, activity: str, simplified_ui: Any) -> Dict[str, Any]:
        """
        根据当前状态规划下一步操作。

        调用 AI Agent 分析当前 UI 状态和用户目标，生成下一步操作计划。

        参数:
            user_goal: 用户的最终目标任务
            activity: 当前 Android Activity 名称
            simplified_ui: 简化后的 UI 树结构

        返回:
            包含操作类型和参数的行动计划字典
        """
        return self.agent.plan_next_action(
            user_goal=user_goal,
            activity=activity,
            simplified_ui=simplified_ui,
            history=self.history,
        )

    def run(self, user_goal: str, max_steps: int = 30) -> None:
        """
        执行自动化任务的主循环。

        通过迭代收集状态、规划操作、执行操作的流程来完成用户目标。
        包含环路检测和执行恢复机制，避免无限循环。

        参数:
            user_goal: 用户要完成的任务目标描述
            max_steps: 最大执行步数，默认为 30，防止无限循环
        """
        for step in range(1, max_steps + 1):
            state = self._collect_state()
            current_activity = state["activity"]
            simplified_ui = state["simplified_ui"]

            plan = self._plan(
                user_goal=user_goal,
                activity=current_activity,
                simplified_ui=simplified_ui,
            )
            action = plan.get("action", {})
            action_type = (action.get("type") or "").upper()

            print(f"[步骤 {step}] 当前 Activity: {current_activity}")
            print(f"[步骤 {step}] 计划操作: {action_type} {action.get('params', {})}")

            # 避免无限循环
            recovered_action = maybe_override_action(self.history, current_activity, action)
            if recovered_action is not action:
                self.logger.warning("Loop detected. Override action to BACK for recovery.")
                action = recovered_action
                plan["action"] = action
                action_type = (action.get("type") or "").upper()

            # 执行操作
            ok = execute_action(self.device, action)
            log_step(
                self.logger,
                step=step,
                activity=current_activity,
                goal=user_goal,
                plan=plan,
                success=ok,
            )
            self.history.append(
                {
                    "step": step,
                    "activity": current_activity,
                    "action": action,
                    "success": ok,
                }
            )
            self.history = self.history[-self.max_history:]

            if action_type == "FINISH":
                self.logger.info("Task finished by agent.")
                break
        else:
            self.logger.warning("Max steps reached. Stop to avoid infinite loop.")
