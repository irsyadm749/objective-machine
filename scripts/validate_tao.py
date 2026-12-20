#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
validate_tao.py — gate for TAO JSON (v1.4).

Checks per TAO:
  six required elements (pertanyaan, kriteria, kondisi, langkah_kerja, dokumen, simpulan)
  kriteria objects: nomor+tahun+sumber+relevansi (or status 'belum ditemukan')
  skor 1-5, skor_komponen 5 keys 1-5, skor == mean(skor_komponen) (±0.1)
  prioritas consistent with skor/materialitas
  kandidat requires skor >= 2.5
  ruang_lingkup, pemicu non-empty
Root: sampling block required.

Exit 0 valid, 1 invalid.
"""
from __future__ import annotations

import json
import re
import sys
from urllib.parse import urlparse
from pathlib import Path

REQUIRED = ["id", "title", "jenis", "entitas", "periode", "skor", "status",
            "pertanyaan", "kondisi", "ruang_lingkup", "pemicu"]
REQUIRED_LISTS = ["kriteria", "langkah_kerja", "dokumen"]
CONCLUSION_KEYS = ["confirm", "refute", "insufficient"]
SKOR_KEYS = ["independensi", "data", "ketepatan", "kriteria", "kemudahan_uji"]
VALID_JENIS = {"efektivitas", "ekonomi", "efisiensi", "kepatuhan", "pengendalian"}
VALID_STATUS = {"kandidat", "pantau", "gugur"}
VALID_PRIORITAS = {"tinggi", "sedang", "pantau"}
VALID_KRITERIA_STATUS = {"berlaku", "diubah", "belum ditemukan"}
VALID_CARA = {"crawl", "wayback", "search"}
REG_PAT = re.compile(r"\b(?:Nomor|No\.?)\s*\d+|\b\d+\s*Tahun\s*\d{4}\b", re.I)


def expected_prioritas(skor: float, materialitas: str) -> str:
    if skor >= 3.5 or (skor >= 3.0 and materialitas == "tinggi"):
        return "tinggi"
    if skor >= 2.5:
        return "sedang"
    return "pantau"


def check_tao(t: dict, idx: int) -> list[str]:
    errs: list[str] = []
    tag = t.get("id", f"index-{idx}")
    for k in REQUIRED:
        v = t.get(k)
        if v is None or (isinstance(v, str) and not v.strip()):
            errs.append(f"{tag}: missing/empty '{k}'")
    for k in REQUIRED_LISTS:
        v = t.get(k)
        if not isinstance(v, list) or not v:
            errs.append(f"{tag}: '{k}' must be a non-empty list")
    rl = t.get("ruang_lingkup")
    if not isinstance(rl, dict) or not all(
            str(rl.get(k, "")).strip() for k in ("entitas", "periode", "wilayah", "pengecualian")):
        errs.append(f"{tag}: ruang_lingkup needs entitas, periode, wilayah, pengecualian")
    pemicu = t.get("pemicu")
    if not isinstance(pemicu, list) or not pemicu:
        errs.append(f"{tag}: 'pemicu' must be a non-empty list")
    else:
        strong = 0
        for i, x in enumerate(pemicu):
            if isinstance(x, dict):
                if not str(x.get("sumber", "")).strip() or not str(x.get("tanggal", "")).strip():
                    errs.append(f"{tag}: pemicu[{i}] needs sumber and tanggal")
                cara = x.get("cara")
                if cara not in VALID_CARA:
                    errs.append(f"{tag}: pemicu[{i}].cara must be crawl|wayback|search")
                if cara in ("crawl", "wayback") or (cara == "search" and x.get("dikonfirmasi") == "ya"):
                    strong += 1
                if not str(x.get("url", "")).strip():
                    errs.append(f"{tag}: pemicu[{i}].url required")
            elif isinstance(x, str):
                errs.append(f"{tag}: pemicu[{i}] must be an object {{sumber,tanggal,url,cara,dikonfirmasi}}")
            else:
                errs.append(f"{tag}: pemicu[{i}] invalid")
        if strong == 0 and pemicu and t.get("status") == "kandidat":
            errs.append(f"{tag}: status kandidat needs at least one confirmed pemicu (crawl/wayback/confirmed search)")

    krit = t.get("kriteria")
    if isinstance(krit, list) and krit:
        for i, k in enumerate(krit):
            if isinstance(k, dict):
                if not str(k.get("nama", "")).strip():
                    errs.append(f"{tag}: kriteria[{i}].nama empty")
                st = k.get("status", "berlaku")
                if st not in VALID_KRITERIA_STATUS:
                    errs.append(f"{tag}: kriteria[{i}].status '{st}' invalid")
                if st != "belum ditemukan":
                    if not (str(k.get("nomor", "")).strip() and str(k.get("tahun", "")).strip()):
                        errs.append(f"{tag}: kriteria[{i}] must cite nomor+tahun or status 'belum ditemukan'")
                    src = str(k.get("sumber", "")).strip()
                    if not src:
                        errs.append(f"{tag}: kriteria[{i}].sumber (URL portal resmi) required")
                    else:
                        path = urlparse(src).path.strip("/")
                        if not path and k.get("status_diverifikasi") == "ya":
                            errs.append(f"{tag}: kriteria[{i}].sumber is a portal root; link the document or set status_diverifikasi 'tidak'")
                    if k.get("status_diverifikasi") not in ("ya", "tidak"):
                        errs.append(f"{tag}: kriteria[{i}].status_diverifikasi must be 'ya' or 'tidak'")
                    if not str(k.get("relevansi", "")).strip():
                        errs.append(f"{tag}: kriteria[{i}].relevansi required")
                    if not str(k.get("ukuran", "")).strip():
                        errs.append(f"{tag}: kriteria[{i}].ukuran (tolok ukur) required")
            elif isinstance(k, str):
                if not (REG_PAT.search(k) or "belum ditemukan" in k.lower()):
                    errs.append(f"{tag}: kriteria[{i}] string must cite a regulation number or 'belum ditemukan'")
            else:
                errs.append(f"{tag}: kriteria[{i}] must be object or string")

    simp = t.get("simpulan")
    if not isinstance(simp, dict):
        errs.append(f"{tag}: 'simpulan' must be an object")
    else:
        for k in CONCLUSION_KEYS:
            if not str(simp.get(k, "")).strip():
                errs.append(f"{tag}: simpulan.{k} is empty")

    if t.get("jenis") and t["jenis"] not in VALID_JENIS:
        errs.append(f"{tag}: jenis '{t['jenis']}' not in {sorted(VALID_JENIS)}")
    if t.get("status") and t["status"] not in VALID_STATUS:
        errs.append(f"{tag}: status '{t['status']}' not in {sorted(VALID_STATUS)}")

    skor = t.get("skor")
    ok_skor = isinstance(skor, (int, float)) and 1 <= skor <= 5
    if not ok_skor:
        errs.append(f"{tag}: skor must be a number 1-5")
    comp = t.get("skor_komponen")
    if not isinstance(comp, dict):
        errs.append(f"{tag}: skor_komponen object required")
    else:
        vals = []
        for k in SKOR_KEYS:
            v = comp.get(k)
            if not isinstance(v, (int, float)) or not 1 <= v <= 5:
                errs.append(f"{tag}: skor_komponen.{k} must be 1-5")
            else:
                vals.append(v)
        if len(vals) == 5 and ok_skor:
            mean = sum(vals) / 5
            if abs(mean - skor) > 0.15:
                errs.append(f"{tag}: skor {skor} != mean(skor_komponen) {mean:.2f}")

    mat = t.get("materialitas")
    mat_val = mat.get("nilai") if isinstance(mat, dict) else None
    if mat_val not in {"tinggi", "sedang", "rendah"}:
        errs.append(f"{tag}: materialitas.nilai must be tinggi/sedang/rendah")
    pri = t.get("prioritas")
    if pri not in VALID_PRIORITAS:
        errs.append(f"{tag}: prioritas '{pri}' invalid")
    elif ok_skor and mat_val in {"tinggi", "sedang", "rendah"}:
        exp = expected_prioritas(skor, mat_val)
        if pri != exp:
            errs.append(f"{tag}: prioritas '{pri}' != expected '{exp}' for skor {skor}, materialitas {mat_val}")

    if t.get("status") == "kandidat" and ok_skor and skor < 2.5:
        errs.append(f"{tag}: status 'kandidat' but skor {skor} < 2.5 (must be 'pantau')")
    return errs


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_tao.py <tao.json>", file=sys.stderr)
        return 2
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    all_errs: list[str] = []
    if not isinstance(data, dict):
        print("root must be an object with 'sampling' and 'taos'", file=sys.stderr)
        return 1
    smp = data.get("sampling")
    if not isinstance(smp, dict) or not all(str(smp.get(k, "")).strip() for k in ("metode", "cakupan", "batasan")):
        all_errs.append("root: sampling needs metode, cakupan, batasan")
    taos = data.get("taos")
    if not isinstance(taos, list) or not taos:
        all_errs.append("root: 'taos' must be a non-empty list")
        taos = []
    for i, t in enumerate(taos):
        all_errs.extend(check_tao(t, i))
    if all_errs:
        print(f"INVALID: {len(all_errs)} problem(s)")
        for e in all_errs:
            print(" -", e)
        return 1
    print(f"OK: {len(taos)} TAO(s) valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
