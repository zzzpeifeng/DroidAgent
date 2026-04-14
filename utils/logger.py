from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict


def _json_default(value: Any) -> str:
    return str(value)


def setup_logger(log_dir: str = "logs", level: int = logging.INFO) -> logging.Logger:
    """
    Configure a logger that writes both console logs and file logs.
    """
    base_dir = Path(__file__).resolve().parent.parent
    target_dir = base_dir / log_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = target_dir / f"droid_agent_{ts}.log"

    logger = logging.getLogger("droid_agent")
    logger.setLevel(level)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info("Logger initialized. File: %s", str(log_file))
    return logger


def log_step(
    logger: logging.Logger,
    *,
    step: int,
    activity: str,
    goal: str,
    plan: Dict[str, Any],
    success: bool,
) -> None:
    """
    Write one structured step record.
    """
    payload = {
        "step": step,
        "activity": activity,
        "goal": goal,
        "plan": plan,
        "success": success,
    }
    logger.info("STEP_RECORD %s", json.dumps(payload, ensure_ascii=False, default=_json_default))
