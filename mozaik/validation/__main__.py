"""Run every registered finding and write the accuracy report.

    python -m mozaik.validation --out out/rapor [--update-docs]
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import time
import traceback

from . import load_all
from .holdout import TEST_OFFSET, TUNED, separate_group, tuned_ids
from .registry import DENENMEDI, GECTI, KALDI, KISMEN

DOC_START = "<!-- DOGRULUK-TABLOSU:BASLA -->"
DOC_END = "<!-- DOGRULUK-TABLOSU:BITIR -->"
HOW_TR = {"kendiliğinden": "kendiliğinden", "ayarlandı": "ayarlandı",
          "tasarımla": "tasarımla", "": "-"}
ICON = {GECTI: "✅", KISMEN: "🟡", KALDI: "❌", DENENMEDI: "⬜"}


def run(out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for f in load_all():
        row = dict(id=f.id, version=f.version, title=f.title, source=f.source,
                   how=f.how, status=DENENMEDI, measured="", criterion="",
                   note="", figure=None, seconds=0.0)
        if f.fn is not None:
            t0 = time.time()
            try:
                res = f.fn()
                row.update(status=res.status, measured=res.measured,
                           criterion=res.criterion, note=res.note)
                if res.figure is not None:
                    name = f"{f.id}.png"
                    res.figure.savefig(os.path.join(out_dir, name), dpi=110,
                                       bbox_inches="tight")
                    row["figure"] = name
                    import matplotlib.pyplot as plt
                    plt.close(res.figure)
            except Exception:  # a crashing test is a failed finding
                row.update(status=KALDI, measured="test hata verdi",
                           note=traceback.format_exc(limit=3))
            row["seconds"] = round(time.time() - t0, 1)
        rows.append(row)
        print(f"{ICON[row['status']]} {row['id']} {row['title']}: "
              f"{row['measured']}", flush=True)
    run_separate_group(rows)
    return rows


def run_separate_group(rows):
    """Re-run every finding whose parameters were tuned, on simulated
    subjects never used in tuning (all seeds shifted)."""
    tuned = tuned_ids()
    fns = {f.id: f.fn for f in load_all() if f.fn is not None}
    with separate_group():
        for row in rows:
            row.setdefault("test_status", "")
            row.setdefault("test_measured", "")
            if row["id"] not in tuned or row["id"] not in fns:
                continue
            t0 = time.time()
            try:
                res = fns[row["id"]]()
                row.update(test_status=res.status, test_measured=res.measured)
                if res.figure is not None:
                    import matplotlib.pyplot as plt
                    plt.close(res.figure)
            except Exception:
                row.update(test_status=KALDI, test_measured="test hata verdi")
            row["seconds"] += round(time.time() - t0, 1)
            print(f"   ayrı grup {ICON[row['test_status']]} {row['id']}: "
                  f"{row['test_measured']}", flush=True)


def summary(rows):
    by_version = {}
    for r in rows:
        v = by_version.setdefault(r["version"], {GECTI: 0, KISMEN: 0,
                                                 KALDI: 0, DENENMEDI: 0})
        v[r["status"]] += 1
    tested = [r for r in rows if r["status"] != DENENMEDI]
    passed = [r for r in tested if r["status"] == GECTI]
    return by_version, len(passed), len(tested), len(rows)


def table_md(rows, figure_prefix=None):
    by_version, n_pass, n_tested, n_all = summary(rows)
    lines = [f"**Toplam: denenen {n_tested} bulgunun {n_pass} tanesi geçti "
             f"(listedeki {n_all} bulgunun {n_pass} tanesi).**", "",
             "| Sürüm | Geçti | Kısmen | Kaldı | Denenmedi |",
             "|---|---|---|---|---|"]
    for v, c in by_version.items():
        lines.append(f"| {v} | {c[GECTI]} | {c[KISMEN]} | {c[KALDI]} | "
                     f"{c[DENENMEDI]} |")
    tuned_rows = [r for r in rows if r.get("test_status")]
    n_t = len(tuned_rows)
    n_tp = sum(r["test_status"] == GECTI for r in tuned_rows)
    n_same = sum(r["test_measured"] == r["measured"] for r in tuned_rows)
    lines += ["", f"**Ayarla tutturulan {n_t} bulgunun {n_tp} tanesi, ayarlamada hiç "
              "kullanılmamış ayrı grupta da geçti.** Ayrı grup: aynı deney, bütün "
              f"rastgele tohumlar {TEST_OFFSET} kaydırılmış (yeni sanal kişiler, yeni "
              "deneme sıraları, yeni gürültü). Ayarlanan parametreler aşağıda." +
              (f" Bunlardan {n_same} tanesinin deneyinde rastlantı yok; ayrı grup "
               "onlar için aynı sonucu verir ve bağımsız bir sınama sayılmaz."
               if n_same else ""),
              "", "| Kod | Bulgu | Kaynak | Durum | Ölçülen | Ölçüt | Nasıl | Ayrı grup |",
              "|---|---|---|---|---|---|---|---|"]
    def cell(x):
        return str(x).replace("|", "\\|")

    def test_cell(r):
        if not r.get("test_status"):
            return "-"
        same = r["test_measured"] == r["measured"]
        return (f"{ICON[r['test_status']]} {r['test_status']}: "
                f"{cell(r['test_measured'])}" +
                (" (aynı sonuç: deneyde rastlantı yok, ayrı grup bu bulguyu "
                 "bağımsız sınayamıyor)" if same else ""))

    for r in rows:
        title = cell(r["title"])
        if figure_prefix is not None and r["figure"]:
            title = f"[{title}]({figure_prefix}{r['figure']})"
        lines.append(f"| {r['id']} | {title} | {cell(r['source'])} | "
                     f"{ICON[r['status']]} {r['status']} | "
                     f"{cell(r['measured'])} | {cell(r['criterion'])} | "
                     f"{HOW_TR.get(r['how'], r['how'])} | {test_cell(r)} |")
    lines += ["", "**Ayarla seçilen parametreler** (her biri bir sonucu tutturmak için "
              "seçildi; bulguları ayrı grupta yeniden doğrulanır):", "",
              "| Parametre | Değer | Yer | Bulgular | Sürüm |", "|---|---|---|---|---|"]
    for t in TUNED:
        lines.append(f"| `{t.parameter}` | {t.value} | {t.where} | "
                     f"{', '.join(t.findings)} | {t.when} |")
    notes = [r for r in rows if r["note"]]
    if notes:
        lines += ["", "**Açıklamalar:**", ""]
        for r in notes:
            lines.append(f"- **{r['id']}**: {r['note'].strip()}")
    return "\n".join(lines)


def report_md(rows):
    parts = ["# Mozaik doğruluk raporu", "",
             "Bu rapor GitHub Actions'ta her çalıştırmada yeniden üretilir.",
             "", table_md(rows), "", "## Grafikler", ""]
    for r in rows:
        if r["figure"]:
            parts += [f"### {r['id']} {r['title']}", "",
                      f"Durum: {ICON[r['status']]} {r['status']} — "
                      f"{r['measured']}", "",
                      f"![{r['id']}]({r['figure']})", ""]
    return "\n".join(parts)


def report_html(rows, out_dir):
    import html as h
    by_version, n_pass, n_tested, n_all = summary(rows)
    cards = []
    for r in rows:
        img = ""
        if r["figure"]:
            with open(os.path.join(out_dir, r["figure"]), "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode()
            img = f'<img src="data:image/png;base64,{b64}" style="max-width:100%">'
        cards.append(
            f"<section><h3>{ICON[r['status']]} {h.escape(r['id'])} "
            f"{h.escape(r['title'])}</h3><p><b>{h.escape(r['status'])}</b> — "
            f"{h.escape(r['measured'])}"
            + (f"<br>Ayrı grup: {ICON[r['test_status']]} <b>{h.escape(r['test_status'])}</b> — "
               f"{h.escape(r['test_measured'])}" if r.get("test_status") else "")
            + f"<br><small>Ölçüt: "
            f"{h.escape(r['criterion'])} · Kaynak: {h.escape(r['source'])} · "
            f"Nasıl: {h.escape(r['how'] or '-')}</small></p>"
            f"{('<p><i>' + h.escape(r['note']) + '</i></p>') if r['note'] else ''}"
            f"{img}</section>")
    return ("<!doctype html><html lang='tr'><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>Mozaik doğruluk raporu</title><style>body{font-family:"
            "system-ui;margin:12px;max-width:900px}section{border-top:1px solid"
            " #ccc;padding:8px 0}</style><h1>Mozaik doğruluk raporu</h1>"
            f"<p><b>Denenen {n_tested} bulgunun {n_pass} tanesi geçti.</b></p>"
            + "".join(cards) + "</html>")


def update_docs(rows, path="docs/DOGRULUK.md"):
    text = open(path, encoding="utf-8").read()
    a, b = text.index(DOC_START), text.index(DOC_END)
    new = (text[: a + len(DOC_START)] + "\n" +
           table_md(rows, figure_prefix="rapor/") + "\n" + text[b:])
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(new)


def check_regressions(rows, baseline_path):
    """Every finding that passed in the committed baseline must still pass."""
    if not os.path.exists(baseline_path):
        return []
    base = json.load(open(baseline_path, encoding="utf-8"))
    now = {r["id"]: r["status"] for r in rows}
    now_t = {r["id"]: r.get("test_status") for r in rows}
    return ([fid for fid in base.get("gecen", []) if now.get(fid) != GECTI] +
            [f"{fid} (ayrı grup)" for fid in base.get("ayri_grupta_gecen", [])
             if now_t.get(fid) != GECTI])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/rapor")
    ap.add_argument("--update-docs", action="store_true",
                    help="refresh docs/DOGRULUK.md, docs/rapor and baseline")
    ap.add_argument("--baseline", default="docs/dogruluk.json")
    args = ap.parse_args(argv)

    rows = run(args.out)
    slim = [{k: v for k, v in r.items()} for r in rows]
    with open(os.path.join(args.out, "sonuclar.json"), "w",
              encoding="utf-8") as fh:
        json.dump(slim, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(args.out, "RAPOR.md"), "w", encoding="utf-8") as fh:
        fh.write(report_md(rows))
    with open(os.path.join(args.out, "rapor.html"), "w", encoding="utf-8") as fh:
        fh.write(report_html(rows, args.out))
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a", encoding="utf-8") as fh:
            fh.write("# Mozaik doğruluk tablosu\n\n" + table_md(rows) +
                     "\n\nGrafikler: bu çalıştırmanın **mozaik-rapor** "
                     "dosyasında (rapor.html telefonda açılır).\n")

    regressions = check_regressions(rows, args.baseline)
    if args.update_docs:
        update_docs(rows)
        with open(args.baseline, "w", encoding="utf-8") as fh:
            json.dump({"gecen": [r["id"] for r in rows if r["status"] == GECTI],
                       "ayri_grupta_gecen": [r["id"] for r in rows
                                             if r.get("test_status") == GECTI]},
                      fh, indent=1)
    if regressions:
        print("GERİLEME: önceden geçen bulgular artık geçmiyor: " +
              ", ".join(regressions), file=sys.stderr)
        if summ:
            with open(summ, "a", encoding="utf-8") as fh:
                fh.write("\n\n## ❌ Gerileme\n\nÖnceden geçen bulgular artık "
                         "geçmiyor: " + ", ".join(regressions) + "\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
