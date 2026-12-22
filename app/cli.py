#!/usr/bin/env python3
"""Command-line interface for Latent (`python3 app/cli.py ...`)."""

from __future__ import annotations

import argparse
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Importable as `app` whatever this folder is called, for example when installed as a skill.
app = sys.modules['app'] = types.ModuleType('app')
app.__path__ = [str(ROOT)]
from app.Analyze.engine import LatentEngine  # noqa: E402
from app.core.schemas import AnalysisRequest  # noqa: E402


def _cmd_analyze(args: argparse.Namespace) -> int:
    engine = LatentEngine()
    req = AnalysisRequest(
        text=args.text,
        target=args.target,
        context=args.context,
        lang=args.lang,
        mode="realtime",
    )
    res = engine.analyze_request(req)
    if args.json:
        print(res.model_dump_json(indent=2))
    else:
        print(
            f"[{res.lang_detected}] stance={res.stance.label}({res.stance.score}) "
            f"valence={res.valence.label}({res.valence.score}) "
            f"arousal={res.arousal_rage.label} substance={res.substance.label} "
            f"sarcasm={res.sarcasm.is_sarcastic}"
        )
    return 0


def _cmd_analyze_batch(args: argparse.Namespace) -> int:
    engine = LatentEngine()
    in_path = Path(args.input)
    out_path = Path(args.output)
    requests: list[AnalysisRequest] = []
    with in_path.open("r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            row = json.loads(stripped)
            requests.append(
                AnalysisRequest(
                    id=row.get("id") or f"row_{len(requests) + 1}",
                    text=row["text"],
                    lang=row.get("lang", "auto"),
                    target=row.get("target", args.target),
                    context=row.get("context"),
                    mode="batch",
                )
            )
    results = engine.analyze_batch(requests)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for res in results:
            f.write(res.model_dump_json() + "\n")
    print(f"Wrote {len(results)} results to {out_path}")
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    import uvicorn

    from app.Analyze.api import create_app

    uvicorn.run(create_app(), host=args.host, port=args.port)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="latent", description="Latent Sentiment & Stance Engine CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_an = sub.add_parser("analyze", help="Analyze a single text")
    p_an.add_argument("--text", required=True)
    p_an.add_argument("--target", default=None)
    p_an.add_argument("--context", default=None)
    p_an.add_argument("--lang", default="auto")
    p_an.add_argument("--json", action="store_true")
    p_an.set_defaults(func=_cmd_analyze)

    p_batch = sub.add_parser("analyze-batch", help="Analyze a JSONL file of texts")
    p_batch.add_argument("--input", required=True)
    p_batch.add_argument("--output", required=True)
    p_batch.add_argument("--target", default=None)
    p_batch.set_defaults(func=_cmd_analyze_batch)

    p_srv = sub.add_parser("serve", help="Start local FastAPI inference server")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8100)
    p_srv.set_defaults(func=_cmd_serve)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
