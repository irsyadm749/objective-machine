#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
lint_overlap.py — flag TAOs whose questions/titles overlap too closely.

Overlap is measured with Jaccard similarity over word sets of title + pertanyaan.
When similarity >= threshold, the TAO must record an explicit `keputusan_merge`
("gabung" or "pisah: <alasan>") so the decision is auditable.

Exit 0 when clean (or decisions recorded), 1 when overlaps lack a recorded decision.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from itertools import combinations
from pathlib import Path


def toks(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("json_file")
    ap.add_argument("--threshold", type=float, default=0.55)
    a = ap.parse_args()
    data = json.loads(Path(a.json_file).read_text(encoding="utf-8"))
    taos = data.get("taos", [])
    problems = []
    for x, y in combinations(taos, 2):
        tx = toks(f"{x.get('title','')} {x.get('pertanyaan','')}")
        ty = toks(f"{y.get('title','')} {y.get('pertanyaan','')}")
        sim = jaccard(tx, ty)
        if sim >= a.threshold:
            decided = any(str(t.get("keputusan_merge", "")).strip() for t in (x, y))
            line = (f"overlap {sim:.2f}: {x.get('id')} <-> {y.get('id')} "
                    f"({'keputusan_merge ada' if decided else 'BELUM ada keputusan_merge'})")
            print(line)
            if not decided:
                problems.append(line)
    if problems:
        print(f"INVALID: {len(problems)} overlap(s) lack keputusan_merge")
        return 1
    print(f"OK: {len(taos)} TAO(s), no unresolved overlap at threshold {a.threshold}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
