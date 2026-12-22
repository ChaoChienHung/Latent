"""Datasets: data/<set>/<split>.jsonl holds one labeled text per line."""
import hashlib
import json

from core import ROOT


def load_cases(name, split):
    """Return the cases and a fingerprint of the file."""
    raw = (ROOT / 'data' / name / f'{split}.jsonl').read_bytes()
    rows = [json.loads(line) for line in raw.decode('utf-8').splitlines() if line.strip()]
    cases = [{'id': row['id'], 'group': row.get('lang', 'auto'), 'expected': row['gold'],
              'request': {'id': row['id'], 'text': row['text'], 'lang': row.get('lang', 'auto'), 'target': row.get('target'),
                          'context': row.get('context'), 'mode': 'batch'}} for row in rows]
    return cases, hashlib.sha256(raw).hexdigest()


def load_context(name):
    """No data is shared between cases."""
    return {}, ''
