"""Engine backend protocol, deterministic bilingual baseline, and optional Ollama client."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from typing import Any, Protocol, runtime_checkable

from latent.schemas import (
    AnalysisRequest,
    AnalysisResult,
    ArousalRagePrediction,
    CalibrationMeta,
    SarcasmPrediction,
    StancePrediction,
    SubstancePrediction,
    ValencePrediction,
    clamp,
)


@runtime_checkable
class EngineBackend(Protocol):
    """Unified inference backend contract."""

    model_id: str

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        """Run multi-dimensional inference on a single request."""
        ...

    def analyze_batch(self, requests: list[AnalysisRequest]) -> list[AnalysisResult]:
        """Run multi-dimensional inference on a sequence of requests."""
        ...


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_WORD_RE = re.compile(r"[a-z0-9']+|[\u4e00-\u9fff]{1,4}")
_CAPS_WORD_RE = re.compile(r"\b[A-Z]{3,}\b")

_ZH_POS = (
    "太棒了", "超棒", "很棒", "不錯", "好用", "喜歡", "支持", "贊成", "同意", "推薦",
    "實用", "有幫助", "改善", "進步", "佛心", "貼心", "優秀", "流暢", "穩定", "清晰",
    "感謝", "值得", "滿意", "安心", "舒服", "乾淨", "建議保留", "延遲降低", "值得參考",
)
_ZH_NEG = (
    "爛", "糟糕", "失望", "討厭", "反對", "不推", "難用", "卡頓", "崩潰", "退步",
    "浪費", "無聊", "縮水", "漲價", "敷衍", "問題", "災難", "誇張", "荒謬", "煩躁",
    "內耗", "糟糕透頂", "不行", "出包", "翻車", "混亂", "閃退", "資料遺失", "卡死",
    "垃圾", "可悲", "噁心", "智障", "腦殘", "廢物", "bug",
)
_EN_POS = (
    "great", "good", "helpful", "love", "like", "support", "agree", "solid", "clean",
    "clear", "fast", "faster", "useful", "impressive", "reliable", "thoughtful",
    "recommend", "improved", "works", "smooth", "smoother", "valuable", "cuts",
    "reduces", "avoids",
)
_EN_NEG = (
    "bad", "broken", "broke", "terrible", "awful", "hate", "oppose", "disagree",
    "worse", "worst", "slow", "bug", "bugs", "buggy", "crash", "crashes", "useless",
    "waste", "disappointed", "annoying", "clutter", "expensive", "regression", "fail",
    "garbage", "trash", "pathetic", "scam", "idiot", "idiots", "stupid", "worthless",
)

_NEGATIONS_ZH = ("不", "沒", "沒有", "不是", "別", "無", "並非")
_NEGATIONS_EN = {"not", "never", "no", "hardly", "barely", "n't"}

_SARCASM_PATTERNS = (
    re.compile(r"(?:^|\s)/s(?:\s|$)", re.IGNORECASE),
    re.compile(r"(?:真是太棒了|太棒了|好棒棒|啊不就好棒|真是佛心|謝主隆恩|超讚的喔)"),
    re.compile(r"(?:太貼心了|真是優秀|真有效率).*(?:多出|壞|bug|漲價|縮水|延誤|卡|等)", re.IGNORECASE),
    re.compile(r"(?:笑死|笑爛).*(?:這就是|好棒|優秀|貼心|進步|優化)"),
    re.compile(r"\b(?:yeah\s+right|as\s+if|thanks\s+for\s+nothing)\b", re.IGNORECASE),
    re.compile(r"(?:'great'|\"great\"|'awesome'|\"awesome\"|sure,\s*(?:great|awesome|brilliant))", re.IGNORECASE),
)

_SARCASM_NEG_CONTRAST = (
    "bug", "bugs", "broke", "broken", "crash", "crashes", "縮水", "漲價", "多出",
    "倒退", "延誤", "壞掉", "nothing", "worse", "fail", "卡死", "等了",
)

_RAGE_ZH = ("噁心", "可悲", "垃圾", "智障", "腦殘", "帶風向", "網軍", "白癡", "滾", "去死", "廢物", "笑死人")
_RAGE_EN = ("stupid", "idiot", "idiots", "garbage", "trash", "pathetic", "wake up", "moron", "scam", "clown", "disgusting", "worthless")

_TOXIC_ZH = ("垃圾", "智障", "腦殘", "白癡", "廢物", "去死", "噁心")
_TOXIC_EN = ("idiot", "idiots", "moron", "trash", "garbage", "worthless", "disgusting")

_SUBSTANCE_MARKERS_ZH = (
    "因為", "但是", "不過", "然而", "例如", "實測", "數據", "比較", "建議", "原因",
    "架構", "指標", "權衡", "經驗", "分析", "觀察", "步驟", "影響", "雖然", "且",
)
_SUBSTANCE_MARKERS_EN = (
    "because", "however", "although", "specifically", "measured", "in fact",
    "evidence", "data", "tradeoff", "comparison", "suggest", "reason", "latency",
    "metric", "architecture", "example", "unlike", "with no clear",
)

_ASPECT_KEYWORDS: dict[str, tuple[str, ...]] = {
    "pricing": ("價格", "漲價", "費用", "收費", "定價", "訂閱", "price", "pricing", "cost", "expensive", "fee"),
    "stability": ("穩定", "崩潰", "閃退", "壞", "bug", "bugs", "crash", "crashes", "broken", "stability", "regression"),
    "performance": ("速度", "延遲", "卡頓", "效能", "慢", "fast", "slow", "latency", "performance", "speed", "smoother"),
    "policy": ("政策", "規定", "條款", "制度", "法案", "規範", "policy", "rule", "regulation", "mandate"),
    "ux": ("介面", "操作", "體驗", "設計", "排版", "流暢", "ui", "ux", "interface", "layout", "design"),
    "privacy": ("隱私", "加密", "資安", "個資", "外洩", "privacy", "security", "encryption", "data leak"),
    "quality": ("品質", "縮水", "細節", "內容", "質量", "quality", "craft", "content", "substance"),
}

_DEICTIC_REFS = (
    "這個", "這項", "這次", "這更新", "這套", "該方案", "該政策",
    "this update", "this feature", "this policy", "the update", "the policy",
)


def detect_language(text: str, hint: str = "auto") -> str:
    """Detect zh-Hant vs en unless a specific BCP-47 hint is provided."""
    if hint and hint.lower() != "auto":
        return hint
    cjk_count = len(_CJK_RE.findall(text))
    ratio = cjk_count / max(1, len(text))
    return "zh-Hant" if (cjk_count >= 2 or ratio >= 0.15) else "en"


def _extract_aspects(text_lower: str) -> list[str]:
    aspects: list[str] = []
    for aspect, keywords in _ASPECT_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            aspects.append(aspect)
    return aspects


def _count_lexicon_hits(text_lower: str, lang: str) -> tuple[int, int]:
    pos_hits = 0
    neg_hits = 0

    if lang.startswith("zh"):
        for term in _ZH_POS:
            idx = text_lower.find(term)
            while idx != -1:
                prefix = text_lower[max(0, idx - 3) : idx]
                if any(neg in prefix for neg in _NEGATIONS_ZH):
                    neg_hits += 1
                else:
                    pos_hits += 1
                idx = text_lower.find(term, idx + len(term))
        for term in _ZH_NEG:
            idx = text_lower.find(term)
            while idx != -1:
                prefix = text_lower[max(0, idx - 3) : idx]
                if any(neg in prefix for neg in _NEGATIONS_ZH):
                    pos_hits += 1
                else:
                    neg_hits += 1
                idx = text_lower.find(term, idx + len(term))

    # Evaluate English clause-by-clause so negation scopes cleanly across short clauses
    for clause in re.split(r"[;,.!?]+", text_lower):
        clause_tokens = _WORD_RE.findall(clause)
        for i, tok in enumerate(clause_tokens):
            window = clause_tokens[max(0, i - 6) : i]
            negated = any(w in _NEGATIONS_EN or w.endswith("n't") for w in window)
            if tok in _EN_POS:
                if negated:
                    neg_hits += 1
                else:
                    pos_hits += 1
            elif tok in _EN_NEG:
                if negated:
                    pos_hits += 1
                else:
                    neg_hits += 1

    return pos_hits, neg_hits


def _is_target_relevant(text_lower: str, target: str | None, context: str | None) -> bool:
    if not target:
        return False
    target_lower = target.lower().strip()
    if target_lower in text_lower:
        return True

    target_tokens = [t for t in _WORD_RE.findall(target_lower) if len(t) >= 2]
    if any(tok in text_lower for tok in target_tokens):
        return True

    if len(target_lower) >= 2:
        for i in range(len(target_lower) - 1):
            bigram = target_lower[i : i + 2]
            if _CJK_RE.search(bigram) and bigram in text_lower:
                return True

    if context:
        ctx_lower = context.lower()
        if target_lower in ctx_lower or any(tok in ctx_lower for tok in target_tokens):
            return True

    if any(ref in text_lower for ref in _DEICTIC_REFS):
        return True

    return False


class LexiconBaselineBackend:
    """Deterministic local baseline covering all 5 dimensions without external models."""

    model_id: str = "latent-baseline-lexicon-v1"

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        started = time.perf_counter()
        text = request.text
        text_lower = text.lower()
        lang = detect_language(text, request.lang)

        # 1. Sarcasm detection
        pattern_sarcasm = any(pat.search(text) for pat in _SARCASM_PATTERNS)
        pos_hits, neg_hits = _count_lexicon_hits(text_lower, lang)
        contrast_sarcasm = pos_hits > 0 and any(tok in text_lower for tok in _SARCASM_NEG_CONTRAST)
        is_sarcastic = bool(pattern_sarcasm or (contrast_sarcasm and ("真是" in text or "喔" in text or "'" in text)))
        sarcasm_conf = clamp(0.86 if pattern_sarcasm else (0.78 if is_sarcastic else 0.85), 0.5, 0.96)

        # 2. Affective valence (with sarcasm anti-inversion guard)
        raw_net = pos_hits - neg_hits
        total_hits = pos_hits + neg_hits
        if is_sarcastic:
            raw_valence_score = clamp(-0.55 - 0.1 * min(3, max(1, pos_hits)), -0.95, -0.35)
            inversion_applied = True
        elif total_hits == 0:
            raw_valence_score = 0.0
            inversion_applied = False
        else:
            raw_valence_score = clamp(raw_net / max(1.5, total_hits), -0.95, 0.95)
            inversion_applied = False

        if raw_valence_score >= 0.2:
            valence_label = "positive"
        elif raw_valence_score <= -0.2:
            valence_label = "negative"
        else:
            valence_label = "neutral"

        valence_conf = clamp(0.55 + 0.35 * abs(raw_valence_score) + (0.06 if is_sarcastic else 0.0), 0.5, 0.95)

        # 3. Arousal & rage-bait (independent of calm negative polarity)
        rage_hits = sum(1 for kw in _RAGE_ZH if kw in text_lower) + sum(1 for kw in _RAGE_EN if kw in text_lower)
        toxic_hits = sum(1 for kw in _TOXIC_ZH if kw in text_lower) + sum(1 for kw in _TOXIC_EN if kw in text_lower)
        excl_count = text.count("!") + text.count("！")
        q_count = text.count("?") + text.count("？")
        caps_count = len(_CAPS_WORD_RE.findall(text))

        rage_bait_score = clamp(
            0.08 + 0.28 * rage_hits + 0.08 * min(4, excl_count) + 0.05 * min(3, q_count) + 0.10 * min(3, caps_count),
            0.0,
            0.98,
        )
        toxicity_score = clamp(0.05 + 0.28 * toxic_hits + 0.12 * rage_hits, 0.0, 0.98)

        if rage_bait_score >= 0.55 or toxicity_score >= 0.55:
            arousal_label = "rage_bait"
        elif rage_bait_score >= 0.24 or excl_count >= 2 or is_sarcastic:
            arousal_label = "heated"
        else:
            arousal_label = "calm"

        arousal_conf = clamp(0.62 + 0.25 * abs(rage_bait_score - 0.35), 0.52, 0.94)

        # 4. Target-aware stance
        if not request.target or not _is_target_relevant(text_lower, request.target, request.context):
            stance = StancePrediction(
                target=request.target,
                label="unrelated",
                score=0.0,
                confidence=0.84 if request.target else 0.95,
            )
        else:
            stance_score = clamp(raw_valence_score, -1.0, 1.0)
            if "支持" in text or "贊成" in text or "support" in text_lower or "agree" in text_lower:
                if not is_sarcastic and "不支持" not in text and "disagree" not in text_lower:
                    stance_score = max(stance_score, 0.65)
            if "反對" in text or "不推" in text or "oppose" in text_lower or "disagree" in text_lower:
                if not is_sarcastic:
                    stance_score = min(stance_score, -0.65)

            if stance_score >= 0.2:
                stance_label = "support"
            elif stance_score <= -0.2:
                stance_label = "oppose"
            else:
                stance_label = "neutral"

            stance = StancePrediction(
                target=request.target,
                label=stance_label,
                score=round(stance_score, 4),
                confidence=round(clamp(0.58 + 0.32 * abs(stance_score), 0.5, 0.94), 4),
            )

        # 5. Substance & aspects
        aspects = _extract_aspects(text_lower)
        reasoning_hits = sum(1 for m in _SUBSTANCE_MARKERS_ZH if m in text_lower) + sum(
            1 for m in _SUBSTANCE_MARKERS_EN if m in text_lower
        )
        char_len = len(text)
        has_digits = bool(re.search(r"\d", text))
        substance_raw = (
            min(0.32, char_len / 160.0)
            + min(0.40, 0.18 * reasoning_hits)
            + min(0.24, 0.12 * len(aspects))
            + (0.10 if has_digits else 0.0)
            - (0.35 if arousal_label == "rage_bait" else 0.0)
        )
        substance_score = clamp(substance_raw, 0.05, 0.96)
        if substance_score >= 0.52 and (reasoning_hits > 0 or len(aspects) >= 1):
            substance_label = "informative"
        elif substance_score >= 0.16 and arousal_label != "rage_bait":
            substance_label = "conversational"
        else:
            substance_label = "low_value"

        latency_ms = round((time.perf_counter() - started) * 1000.0, 3)

        return AnalysisResult(
            schema_version="1.0",
            id=request.id,
            lang_detected=lang,
            stance=stance,
            valence=ValencePrediction(
                label=valence_label,
                score=round(raw_valence_score, 4),
                confidence=round(valence_conf, 4),
            ),
            arousal_rage=ArousalRagePrediction(
                label=arousal_label,
                rage_bait_score=round(rage_bait_score, 4),
                toxicity_score=round(toxicity_score, 4),
                confidence=round(arousal_conf, 4),
            ),
            substance=SubstancePrediction(
                label=substance_label,
                score=round(substance_score, 4),
                aspects=aspects,
            ),
            sarcasm=SarcasmPrediction(
                is_sarcastic=is_sarcastic,
                confidence=round(sarcasm_conf, 4),
                inversion_applied=inversion_applied,
            ),
            calibration=CalibrationMeta(calibrated=False, method="heuristic_baseline"),
            model_id=self.model_id,
            latency_ms=latency_ms,
        )

    def analyze_batch(self, requests: list[AnalysisRequest]) -> list[AnalysisResult]:
        return [self.analyze(req) for req in requests]


class OllamaBackend:
    """Optional local Ollama small-LLM backend with strict schema validation and fallback."""

    def __init__(
        self,
        model_name: str = "qwen2.5:7b",
        base_url: str = "http://localhost:11434",
        timeout_seconds: float = 30.0,
    ) -> None:
        self.model_name = model_name
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.model_id = f"latent-ollama-{model_name}"
        self._fallback = LexiconBaselineBackend()

    def _build_prompt(self, req: AnalysisRequest) -> str:
        payload = {
            "text": req.text,
            "target": req.target,
            "context": req.context,
            "lang": req.lang,
        }
        return (
            "You are a precise multi-dimensional sentiment and stance analyzer. "
            "Return ONLY a JSON object with keys: stance, valence, arousal_rage, substance, sarcasm.\n"
            "Rules:\n"
            "- stance: {label: support|oppose|neutral|unrelated, score: [-1,1], confidence: [0,1]}\n"
            "- valence: {label: positive|neutral|negative, score: [-1,1], confidence: [0,1]}\n"
            "- arousal_rage: {label: calm|heated|rage_bait, rage_bait_score: [0,1], toxicity_score: [0,1], confidence: [0,1]}\n"
            "- substance: {label: informative|conversational|low_value, score: [0,1], aspects: list[str]}\n"
            "- sarcasm: {is_sarcastic: bool, confidence: [0,1], inversion_applied: bool}\n"
            f"Input:\n{json.dumps(payload, ensure_ascii=False)}"
        )

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        started = time.perf_counter()
        body = json.dumps(
            {
                "model": self.model_name,
                "prompt": self._build_prompt(request),
                "format": "json",
                "stream": False,
                "options": {"temperature": 0.0},
            }
        ).encode("utf-8")
        http_req = urllib.request.Request(
            f"{self.base_url}/api/generate",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(http_req, timeout=self.timeout_seconds) as resp:
                raw_resp = json.loads(resp.read().decode("utf-8"))
            parsed: dict[str, Any] = json.loads(raw_resp.get("response", "{}"))
            stance_raw = parsed["stance"]
            val_raw = parsed["valence"]
            arousal_raw = parsed["arousal_rage"]
            sub_raw = parsed["substance"]
            sar_raw = parsed["sarcasm"]
            latency_ms = round((time.perf_counter() - started) * 1000.0, 3)

            return AnalysisResult(
                schema_version="1.0",
                id=request.id,
                lang_detected=detect_language(request.text, request.lang),
                stance=StancePrediction(
                    target=request.target,
                    label=stance_raw["label"],
                    score=clamp(stance_raw["score"], -1.0, 1.0),
                    confidence=clamp(stance_raw["confidence"], 0.0, 1.0),
                ),
                valence=ValencePrediction(
                    label=val_raw["label"],
                    score=clamp(val_raw["score"], -1.0, 1.0),
                    confidence=clamp(val_raw["confidence"], 0.0, 1.0),
                ),
                arousal_rage=ArousalRagePrediction(
                    label=arousal_raw["label"],
                    rage_bait_score=clamp(arousal_raw["rage_bait_score"], 0.0, 1.0),
                    toxicity_score=clamp(arousal_raw["toxicity_score"], 0.0, 1.0),
                    confidence=clamp(arousal_raw["confidence"], 0.0, 1.0),
                ),
                substance=SubstancePrediction(
                    label=sub_raw["label"],
                    score=clamp(sub_raw["score"], 0.0, 1.0),
                    aspects=[str(a) for a in sub_raw.get("aspects", [])],
                ),
                sarcasm=SarcasmPrediction(
                    is_sarcastic=bool(sar_raw["is_sarcastic"]),
                    confidence=clamp(sar_raw["confidence"], 0.0, 1.0),
                    inversion_applied=bool(sar_raw.get("inversion_applied", sar_raw["is_sarcastic"])),
                ),
                calibration=CalibrationMeta(calibrated=False, method="ollama_zero_temp"),
                model_id=self.model_id,
                latency_ms=latency_ms,
            )
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, TypeError, json.JSONDecodeError):
            return self._fallback.analyze(request)

    def analyze_batch(self, requests: list[AnalysisRequest]) -> list[AnalysisResult]:
        return [self.analyze(req) for req in requests]


def create_backend(name: str = "baseline", **kwargs: Any) -> EngineBackend:
    """Instantiate a configured inference backend by name."""
    normalized = (name or "baseline").strip().lower()
    if normalized in {"baseline", "lexicon"}:
        return LexiconBaselineBackend()
    if normalized == "ollama":
        return OllamaBackend(**kwargs)
    raise ValueError(f"Unknown backend: {name}")
