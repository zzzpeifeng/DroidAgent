from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from openai import OpenAI


class DroidAgent:
    def __init__(
        self,
        api_key: str,
        model: str = "deepseek-chat",
        base_url: Optional[str] = None,
        system_prompt_path: Optional[str] = None,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required.")

        client_kwargs: Dict[str, Any] = {"api_key": api_key}
        if base_url:
            client_kwargs["base_url"] = base_url
        self.client = OpenAI(**client_kwargs)
        self.model = model

        default_prompt_path = (
            Path(__file__).resolve().parent.parent / "prompts" / "system_prompt_cn.md"
        )
        prompt_file = Path(system_prompt_path) if system_prompt_path else default_prompt_path
        self.system_prompt = prompt_file.read_text(encoding="utf-8")

    def build_user_prompt(
        self,
        user_goal: str,
        activity: str,
        simplified_ui: List[Dict[str, Any]],
        history: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        history = history or []
        payload = {
            "user_goal": user_goal,
            "activity": activity,
            "recent_history": history[-5:],
            "simplified_ui": simplified_ui,
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    def plan_next_action(
        self,
        user_goal: str,
        activity: str,
        simplified_ui: List[Dict[str, Any]],
        history: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.2,
    ) -> Dict[str, Any]:
        user_prompt = self.build_user_prompt(
            user_goal=user_goal,
            activity=activity,
            simplified_ui=simplified_ui,
            history=history,
        )

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        content = response.choices[0].message.content or "{}"
        return self.parse_action(content)

    @staticmethod
    def parse_action(raw_json: str) -> Dict[str, Any]:
        try:
            action_data = json.loads(raw_json)
        except json.JSONDecodeError as exc:
            raise ValueError(f"LLM did not return valid JSON: {exc}") from exc

        if "action" not in action_data:
            raise ValueError("Invalid action payload: missing 'action' field.")

        action = action_data.get("action", {})
        if not isinstance(action, dict) or "type" not in action:
            raise ValueError("Invalid action payload: missing action.type.")

        if "params" not in action or not isinstance(action.get("params"), dict):
            action["params"] = {}
            action_data["action"] = action

        return action_data
