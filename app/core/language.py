"""Language detection shared by analyzers."""

from __future__ import annotations

import re

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def detect_language(text: str, hint: str = "auto") -> str:
    """Detect zh-Hant vs en unless a specific BCP-47 hint is provided."""
    if hint and hint.lower() != "auto":
        return hint
    cjk_count = len(_CJK_RE.findall(text))
    ratio = cjk_count / max(1, len(text))
    return "zh-Hant" if (cjk_count >= 2 or ratio >= 0.15) else "en"
