from __future__ import annotations

import os

from dotenv import load_dotenv

from core.agent import DroidAgent
from core.device import AndroidDevice
from core.runner import TaskRunner
from utils.logger import setup_logger


def run(user_goal: str, max_steps: int = 30) -> None:
    load_dotenv()
    logger = setup_logger()
    api_key = os.getenv("Z_API_KEY") or os.getenv("OPENAI_API_KEY")
    model = os.getenv("Z_MODEL") or os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
    base_url = os.getenv("Z_BASE_URL") or os.getenv("OPENAI_BASE_URL")
    if base_url:
        # Allow values like "<https://...>" in .env.
        base_url = base_url.strip()

    if not api_key:
        raise ValueError(
            "Missing API key. Set Z_API_KEY (preferred) or OPENAI_API_KEY in .env."
        )

    # Safety reminder before any automation starts.
    logger.info("Safety check: ensure ADB debugging is enabled and device is connected.")

    device = AndroidDevice()
    if not device.is_device_ready():
        raise RuntimeError("Android device is not ready. Check USB/ADB connection.")

    agent = DroidAgent(api_key=api_key, model=model, base_url=base_url)
    logger.info("Model config loaded. model=%s base_url=%s", model, base_url or "default")
    runner = TaskRunner(device=device, agent=agent, logger=logger)
    runner.run(user_goal=user_goal, max_steps=max_steps)


if __name__ == "__main__":
    logger = setup_logger()
    logger.info("Interactive mode started. Type 'exit' / 'quit' / 'q' to stop.")

    while True:
        goal = input("Enter your Android task instruction: ").strip()
        if not goal:
            continue
        if goal.lower() in {"exit", "quit", "q"}:
            logger.info("Exit interactive mode.")
            break

        try:
            run(goal)
        except Exception as e:
            logger.error(f"Error running task: {e}")
