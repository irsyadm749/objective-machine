#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
sample_report.py — build the `sampling` block and a source table from crawl manifests.

Reads one or more index.jsonl files (crawl outputs) and either prints the sampling JSON,
writes a sumber_log.md, or updates the `sampling` field of a tao.json so counts are never
typed by hand.

Usage:
  uv run scripts/sample_report.py crawl_out [crawl_out2 ...]
  uv run scripts/sample_report.py crawl_out --update tao.json --issue "Isu X"
  uv run scripts/sample_report.py crawl_out --sumber-log crawl_out/sumber_log.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_manifest(paths: list[str]) -> list[dict]:
    rows: list[dict] = []
    for p in paths:
        f = Path(p) / "index.jsonl" if Path(p).is_dir() else Path(p)
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def classify(rows: list[dict]) -> dict:
    blocked_no_archive = [r for r in rows if "no-archive-snapshot" in (r.get("error") or "")]
    blocked_other = [r for r in rows if (r.get("error") or "").startswith("robots-blocked")
                     and "no-archive-snapshot" not in (r.get("error") or "")]
    extracted = [r for r in rows if r.get("file")]
    via_wayback = [r for r in rows if r.get("via_wayback")]
    dups = [r for r in rows if r.get("duplicate_of")]
    return {
        "total": len(rows),
        "extracted": len(extracted),
        "wayback": len(via_wayback),
        "duplicates": len(dups),
        "blocked_no_archive": len(blocked_no_archive),
        "blocked_other": len(blocked_other),
        "rows": rows,
    }


def sampling_block(paths: list[str], c: dict, issue: str = "") -> dict:
    metode = f"purposif — {c['total']} seed URL dari {', '.join(paths)}"
    cakupan = (f"{c['extracted']} dari {c['total']} seed terekstrak; {c['blocked_no_archive']} diblokir robots.txt "
               f"tanpa snapshot arsip; {c['wayback']} via wayback; {c['duplicates']} duplikat")
    return {
        "metode": metode,
        "cakupan": cakupan,
        "batasan": "Bukan sensus pemberitaan; simpulan hanya berlaku untuk sampel portal ini",
    }


def sumber_table(c: dict) -> str:
    lines = ["| URL | Status | Tanggal | Cara | Terkonfirmasi | Catatan |", "|---|---|---|---|---|---|"]
    for r in c["rows"]:
        if r.get("file"):
            cara = "wayback" if r.get("via_wayback") else "crawl"
            konf, note = "ya", ("duplikat dari " + r["duplicate_of"]) if r.get("duplicate_of") else "-"
        elif "no-archive-snapshot" in (r.get("error") or ""):
            cara, konf, note = "search", "tidak", "robots-blocked; no-archive-snapshot"
        elif (r.get("error") or "").startswith("robots-blocked"):
            cara, konf, note = "search", "tidak", r.get("error")
        elif r.get("error"):
            cara, konf, note = "search", "tidak", r.get("error")
        else:
            cara, konf, note = "search", "tidak", "tidak terekstrak"
        lines.append(f"| {r['url']} | {r.get('status') or '-'} | {r.get('date') or '-'} | "
                     f"{cara} | {konf} | {note} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--update", help="tao.json to update with the generated sampling block")
    ap.add_argument("--sumber-log", help="write a sumber_log.md here")
    ap.add_argument("--issue", default="")
    a = ap.parse_args()
    c = classify(load_manifest(a.paths))
    blk = sampling_block(a.paths, c, a.issue)
    print(json.dumps(blk, ensure_ascii=False, indent=2))
    if a.sumber_log:
        Path(a.sumber_log).write_text("# Sumber log\n\n" + sumber_table(c), encoding="utf-8")
        print(f"wrote {a.sumber_log}")
    if a.update:
        p = Path(a.update)
        d = json.loads(p.read_text(encoding="utf-8"))
        d["sampling"] = blk
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"updated sampling in {a.update}")


if __name__ == "__main__":
    main()
