#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
render_tao.py — render tao.json to tao_kandidat.md and matriks_verifikasi.md.
Keeps Markdown derived from validated JSON so they cannot drift apart.

Usage: uv run scripts/render_tao.py tao.json --out-dir .
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def render_md(data: dict) -> str:
    out = [f"# Kandidat Tentative Audit Objective (TAO) — {data.get('issue', '')}", ""]
    smp = data.get("sampling", {})
    out += [
        f"Sampling: {smp.get('metode', '-')} — {smp.get('cakupan', '-')}. "
        f"Batasan: {smp.get('batasan', '-')}.", ""
    ]
    for t in data["taos"]:
        rl = t.get("ruang_lingkup", {})
        comp = t.get("skor_komponen", {})
        mat = t.get("materialitas", {})
        out += [f"### {t['id']} — {t['title']}", ""]
        out.append(f"- **Jenis:** {t['jenis']} | **Periode:** {t['periode']}")
        out.append(f"- **Entitas:** {t['entitas']}")
        out.append(f"- **Ruang lingkup:** {rl.get('entitas','-')} / {rl.get('wilayah','-')} / "
                   f"{rl.get('periode','-')} / pengecualian: {rl.get('pengecualian','-')}")
        out.append(f"- **Skor:** {t['skor']} (" + ", ".join(f"{k} {v}" for k, v in comp.items()) + ")")
        out.append(f"- **Status:** {t['status']} | **Prioritas:** {t['prioritas']} | "
                   f"**Materialitas:** {mat.get('nilai','-')} — {mat.get('alasan','-')}")
        pems = []
        for x in t.get("pemicu", []):
            if isinstance(x, dict):
                pems.append(f"{x.get('sumber','-')} ({x.get('tanggal','-')}; {x.get('cara','-')}"
                            + ("" if x.get("dikonfirmasi") == "ya" else ", belum dikonfirmasi") + ")")
            else:
                pems.append(str(x))
        out.append(f"- **Pemicu:** {'; '.join(pems)}")
        out += ["", "**1. Pertanyaan**", t["pertanyaan"], ""]
        out += ["**2. Kriteria**"]
        for k in t["kriteria"]:
            if isinstance(k, dict):
                if k.get("status") == "belum ditemukan":
                    out.append(f"- {k.get('nama','-')} — **belum ditemukan**")
                else:
                    out.append(f"- {k.get('nama','-')} ({k.get('jenis','')} {k.get('nomor','')}/{k.get('tahun','')}"
                               + (f", {k['pasal']}" if k.get("pasal") else "")
                               + f") — ukuran: {k.get('ukuran','-')}; sumber: {k.get('sumber','-')}"
                               + f"; relevansi: {k.get('relevansi','-')}")
            else:
                out.append(f"- {k}")
        out += ["", "**3. Kondisi (dugaan awal)**", t["kondisi"], ""]
        out += ["**4. Langkah kerja tim pemeriksa** (generik)"]
        for i, s in enumerate(t["langkah_kerja"], 1):
            out.append(f"{i}. {s}")
        out += ["", "**5. Dokumen yang diperlukan** (generik)", "| Dokumen | Pemilik | Kegunaan |", "|---|---|---|"]
        for d in t["dokumen"]:
            if isinstance(d, dict):
                out.append(f"| {d.get('nama','-')} | {d.get('pemilik','-')} | {d.get('kegunaan','-')} |")
            else:
                out.append(f"| {d} | - | - |")
        simp = t["simpulan"]
        out += ["", "**6. Simpulan sementara**",
                f"- Mengonfirmasi: {simp['confirm']}",
                f"- Membantah: {simp['refute']}",
                f"- Data kurang: {simp['insufficient']}", "", "---", ""]
    out += ["## Matriks prioritas", "",
            "| ID | Pertanyaan singkat | Skor | Kriteria | Status | Prioritas |",
            "|---|---|---|---|---|---|"]
    if data.get("catatan_istilah"):
        out += ["", f"> **Catatan istilah:** {data['catatan_istilah']}", ""]
    for t in data["taos"]:
        out.append(f"| {t['id']} | {t['title']} | {t['skor']} | "
                   f"{t['skor_komponen'].get('kriteria','-')} | {t['status']} | {t['prioritas']} |")
    return "\n".join(out) + "\n"


def render_matrix(data: dict) -> str:
    lines = ["# Matriks verifikasi", "",
             "| TAO | Pemicu | Kriteria terverifikasi | Kriteria belum ditemukan | Status |",
             "|---|---|---|---|---|"]
    for t in data["taos"]:
        ver = [k.get("nama", "") for k in t["kriteria"] if isinstance(k, dict) and k.get("status") != "belum ditemukan"]
        miss = [k.get("nama", "") for k in t["kriteria"] if isinstance(k, dict) and k.get("status") == "belum ditemukan"]
        pem = [x.get("sumber", str(x)) if isinstance(x, dict) else str(x) for x in t.get("pemicu", [])]
        lines.append(f"| {t['id']} | {'; '.join(pem)[:90]} | "
                     f"{len(ver)} kriteria | {'; '.join(miss) or '-'} | {t['status']} |")
    smp = data.get("sampling", {})
    lines += ["", "## Catatan sampling", f"- Metode: {smp.get('metode','-')}",
              f"- Cakupan: {smp.get('cakupan','-')}", f"- Batasan: {smp.get('batasan','-')}"]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("json_file")
    ap.add_argument("--out-dir", default=".")
    a = ap.parse_args()
    data = json.loads(Path(a.json_file).read_text(encoding="utf-8"))
    d = Path(a.out_dir)
    (d / "tao_kandidat.md").write_text(render_md(data), encoding="utf-8")
    (d / "matriks_verifikasi.md").write_text(render_matrix(data), encoding="utf-8")
    print(f"rendered {len(data['taos'])} TAO -> {d}/tao_kandidat.md, {d}/matriks_verifikasi.md")


if __name__ == "__main__":
    main()
