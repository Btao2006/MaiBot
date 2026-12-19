"""诺诺手机端专属实时生活上下文读取器（轻量零依赖，mtime 缓存）。

由 phone-gateway 在衣柜换装、天气刷新、送礼或备忘更新时原子写入
`/MaiMBot/data/nono_lifestyle_context.json`，本模块在私聊提示词构建时
直接读取并拼入系统上下文，让诺诺在日常闲聊中始终自然感知自己的今日穿搭、
所在城市实时天气、珍藏的主人礼物与关于主人的备忘。
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Optional, Tuple

DEFAULT_CONTEXT_PATH = Path("/MaiMBot/data/nono_lifestyle_context.json")
_CACHE: Tuple[str, float, str] = ("", -1.0, "")


def is_phone_only_mode() -> bool:
    """是否处于纯手机 App 精简模式（跳过 QQ / Telegram / 微信等外部内置适配器）。"""
    return os.environ.get("NONO_PHONE_ONLY", "").strip().lower() in {"1", "true", "yes", "on"}


def _resolve_context_path() -> Path:
    custom = os.environ.get("NONO_CONTEXT_FILE", "").strip()
    if custom:
        return Path(custom)
    if DEFAULT_CONTEXT_PATH.exists():
        return DEFAULT_CONTEXT_PATH
    return Path.cwd() / "data" / "nono_lifestyle_context.json"


def format_nono_lifestyle_context(data: Any) -> str:
    """将 JSON 字典格式化为紧凑、自然的私聊背景提示块。"""
    if not isinstance(data, dict):
        return ""

    lines = []

    outfit = data.get("outfit")
    if isinstance(outfit, dict):
        name = str(outfit.get("name") or "").strip()
        note = str(outfit.get("note") or "").strip()
        if name:
            lines.append(f"- 今日穿搭：{name}" + (f"（{note}）" if note else ""))

    weather = data.get("weather")
    if isinstance(weather, dict) and weather.get("ok"):
        city = str(weather.get("city") or "").strip()
        summary = str(weather.get("summary") or "").strip()
        advice = str(weather.get("advice") or "").strip()
        if city and summary:
            lines.append(f"- 实时天气：{city} {summary}" + (f"（{advice}）" if advice else ""))

    gifts = data.get("gifts")
    if isinstance(gifts, list) and gifts:
        clean_gifts = [str(g).strip() for g in gifts[:5] if str(g).strip()]
        if clean_gifts:
            lines.append(f"- 主人送过并珍藏的礼物：{'、'.join(clean_gifts)}")

    notes = data.get("notes")
    if isinstance(notes, list) and notes:
        clean_notes = [str(n).strip() for n in notes[:8] if str(n).strip()]
        if clean_notes:
            lines.append(f"- 关于主人的备忘（牢记在心，自然贴心照顾）：{'；'.join(clean_notes)}")

    if not lines:
        return ""
    return "【诺诺实时生活状态】\n" + "\n".join(lines)


def load_nono_lifestyle_prompt(path: Optional[Path] = None) -> str:
    """带 mtime 内存缓存读取生活上下文，文件不存在或损坏时静默降级返回空串。"""
    global _CACHE
    target = path or _resolve_context_path()
    key = str(target)
    try:
        st = target.stat()
    except OSError:
        return ""

    cached_key, cached_mtime, cached_text = _CACHE
    if cached_key == key and cached_mtime == st.st_mtime:
        return cached_text

    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
        text = format_nono_lifestyle_context(raw)
    except Exception:
        text = ""

    _CACHE = (key, st.st_mtime, text)
    return text
