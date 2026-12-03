"""Command-line interface for Latent (`python3 -m latent ...`)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from latent.backend import create_backend
from latent.metrics import evaluate_dataset
from latent.schemas import AnalysisRequest


def _cmd_analyze(args: argparse.Namespace) -> int:
    backend = create_backend(args.backend)
    req = AnalysisRequest(
        text=args.text,
        target=args.target,
        context=args.context,
        lang=args.lang,
        mode="realtime",
    )
    res = backend.analyze(req)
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
    backend = create_backend(args.backend)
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
    results = backend.analyze_batch(requests)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for res in results:
            f.write(res.model_dump_json() + "\n")
    print(f"Wrote {len(results)} results to {out_path}")
    return 0


def _cmd_eval(args: argparse.Namespace) -> int:
    backend = create_backend(args.backend)
    report = evaluate_dataset(args.dataset, backend)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Model: {report['model_id']} | Examples: {report['num_examples']} | Schema: {report['schema_conformance_rate']:.2%}")
        for dim, stats in report["dimensions"].items():
            print(f"  {dim:12s} F1={stats['macro_f1']:.4f} Acc={stats['accuracy']:.4f} ECE={stats['ece']:.4f} Brier={stats['brier']:.4f}")
        sar = report["sarcasm"]
        print(f"  {'sarcasm':12s} F1={sar['macro_f1']:.4f} SliceRecall={sar['sarcastic_slice_recall']:.4f} ECE={sar['ece']:.4f}")
        print(f"  latency_ms   p50={report['latency_ms']['p50']} p95={report['latency_ms']['p95']}")
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    import uvicorn

    from latent.api import create_app

    backend = create_backend(args.backend)
    application = create_app(backend=backend)
    uvicorn.run(application, host=args.host, port=args.port)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="latent", description="Latent Sentiment & Stance Engine CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_an = sub.add_parser("analyze", help="Analyze a single text")
    p_an.add_argument("--text", required=True)
    p_an.add_argument("--target", default=None)
    p_an.add_argument("--context", default=None)
    p_an.add_argument("--lang", default="auto")
    p_an.add_argument("--backend", default="baseline")
    p_an.add_argument("--json", action="store_true")
    p_an.set_defaults(func=_cmd_analyze)

    p_batch = sub.add_parser("analyze-batch", help="Analyze a JSONL file of texts")
    p_batch.add_argument("--input", required=True)
    p_batch.add_argument("--output", required=True)
    p_batch.add_argument("--target", default=None)
    p_batch.add_argument("--backend", default="baseline")
    p_batch.set_defaults(func=_cmd_analyze_batch)

    p_eval = sub.add_parser("eval", help="Evaluate a backend on a labeled JSONL dataset")
    p_eval.add_argument("--dataset", default="eval/seed_v1.jsonl")
    p_eval.add_argument("--backend", default="baseline")
    p_eval.add_argument("--json", action="store_true")
    p_eval.set_defaults(func=_cmd_eval)

    p_srv = sub.add_parser("serve", help="Start local FastAPI inference server")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8100)
    p_srv.add_argument("--backend", default="baseline")
    p_srv.set_defaults(func=_cmd_serve)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
