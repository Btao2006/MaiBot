import json
from pathlib import Path

from src.common.nono_context import (
    format_nono_lifestyle_context,
    is_phone_only_mode,
    load_nono_lifestyle_prompt,
)


def test_format_nono_lifestyle_context_full():
    text = format_nono_lifestyle_context(
        {
            "outfit": {"name": "冬日雪花围巾毛衣", "note": "软乎乎奶油白毛衣"},
            "weather": {"ok": True, "city": "洛阳市", "summary": "多云 4°C", "advice": "多穿外套"},
            "gifts": ["🎀蓝鲸珍珠发夹", "🌌深海星空投影灯"],
            "notes": ["[喜好]喜欢冰美式", "[忌口]不吃香菜"],
        }
    )
    assert "【诺诺实时生活状态】" in text
    assert "冬日雪花围巾毛衣" in text
    assert "洛阳市 多云 4°C" in text
    assert "蓝鲸珍珠发夹" in text
    assert "不吃香菜" in text


def test_load_nono_lifestyle_prompt_caches_and_reloads(tmp_path: Path):
    f = tmp_path / "ctx.json"
    assert load_nono_lifestyle_prompt(f) == ""

    f.write_text(json.dumps({"outfit": {"name": "经典女仆裙"}}), encoding="utf-8")
    first = load_nono_lifestyle_prompt(f)
    assert "经典女仆裙" in first

    f.write_text(json.dumps({"outfit": {"name": "深海泡泡睡衣"}}), encoding="utf-8")
    # Force distinct mtime
    import os
    st = f.stat()
    os.utime(f, (st.st_atime + 2, st.st_mtime + 2))
    second = load_nono_lifestyle_prompt(f)
    assert "深海泡泡睡衣" in second


def test_is_phone_only_mode(monkeypatch):
    monkeypatch.delenv("NONO_PHONE_ONLY", raising=False)
    assert not is_phone_only_mode()
    monkeypatch.setenv("NONO_PHONE_ONLY", "1")
    assert is_phone_only_mode()
