"""Build Mozaik's atlas connection table from a public human connectome.

Run once, in GitHub Actions, never at runtime. It downloads the structural
connectivity matrices of 88 healthy adults, averages them, folds the 90 atlas
regions into Mozaik's populations and writes one small table into the repo.
The raw data stays outside the repo: only the derived table is committed.

    Source: Human brain structural connectivity matrices - ready for
            modelling. Scientific Data 9, 486 (2022).
    Data:   OSF, DOI 10.17605/OSF.IO/YW5VF
    Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)

Usage:
    python3 scripts/veri/aal_baglanti.py [--cikti mozaik/veri]
"""
from __future__ import annotations

import argparse
import io
import re
import json
import os
import sys
import urllib.request
from typing import List, Tuple

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aal_eslesme as E  # noqa: E402

DUGUM = "yw5vf"
API = "https://api.osf.io/v2/nodes/{}/files/osfstorage/"
KAYNAK_ADI = "AAL90 yapisal baglanti (88 saglikli yetiskin)"
KAYNAK_DOI = "10.17605/OSF.IO/YW5VF"
KAYNAK_LISANS = "CC BY 4.0"
KAYNAK_ATIF = (
    "Skoch, A., Rehak Buckova, B., Mares, J., Tintera, J., Sanda, P., "
    "Jajcay, L., Horacek, J., Spaniel, F. & Hlinka, J. Human brain "
    "structural connectivity matrices - ready for modelling. "
    "Scientific Data 9, 486 (2022). doi:10.1038/s41597-022-01596-9"
)
MATRIS_KLASORU = "structural_connectivity_matrices"
ETIKET_DOSYASI = "AAL_regions.csv"


def _json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def _listele(url: str) -> List[dict]:
    """Every entry of one OSF folder, following the pages."""
    out: List[dict] = []
    while url:
        d = _json(url)
        out.extend(d.get("data", []))
        url = (d.get("links") or {}).get("next")
    return out


def _indir(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=600) as r:
        return r.read()


def _bul(girdiler: List[dict], ad: str) -> dict | None:
    for g in girdiler:
        if g["attributes"]["name"] == ad:
            return g
    return None


def _alt_url(girdi: dict) -> str:
    return girdi["relationships"]["files"]["links"]["related"]["href"]


def veriyi_cek(dugum: str = DUGUM) -> Tuple[List[str], np.ndarray]:
    """The atlas labels in matrix order and the per-subject matrices."""
    kok = _listele(API.format(dugum))
    etiket = _bul(kok, ETIKET_DOSYASI)
    klasor = _bul(kok, MATRIS_KLASORU)
    if etiket is None or klasor is None:
        adlar = ", ".join(sorted(g["attributes"]["name"] for g in kok))
        raise SystemExit("OSF kokunde beklenen dosyalar yok. Bulunanlar: " + adlar)

    ham = _indir(etiket["links"]["download"]).decode("utf-8-sig")

    matrisler = []
    for g in _listele(_alt_url(klasor)):
        a = g["attributes"]
        if a["kind"] != "file" or not a["name"].lower().endswith(".csv"):
            continue
        metin = _indir(g["links"]["download"]).decode("utf-8-sig")
        m = np.genfromtxt(io.StringIO(metin), delimiter=_ayirici(metin))
        matrisler.append(m)
    if not matrisler:
        raise SystemExit("Matris klasorunde csv yok.")
    M = np.stack(matrisler)
    etiketler = _etiketleri_ayikla(ham, M.shape[1])
    print("Etiket dosyasinin basi:", repr(ham[:200]))
    print(f"{len(etiketler)} etiket ayiklandi, ilk besi: {etiketler[:5]}")
    if M.shape[1] != len(etiketler):
        raise SystemExit(
            f"Etiket sayisi {len(etiketler)} matris boyutu {M.shape[1]} ile uyusmuyor."
        )
    return etiketler, M


def _satirdan_adlar(satir: str) -> List[str]:
    """The region names on one line, in order; a bare number is an index."""
    adlar: List[str] = []
    for parca in re.split(r"[,;\t]+|\s+", satir):
        p = parca.strip().strip('"').strip("'")
        if not p or re.fullmatch(r"[-+]?[0-9]*[.]?[0-9]+", p):
            continue
        if re.fullmatch(r"[A-Za-z][A-Za-z0-9_.\-]*", p):
            adlar.append(p)
    return adlar


def _etiketleri_ayikla(ham: str, n: int) -> List[str]:
    """Region names in matrix order, whatever shape the label file has.

    The file may be one name per line, one line of comma-separated names, or
    an index and a name per line, with any of comma, tab, semicolon or spaces
    between them. So every token is read in order and the ones that look like
    a name are kept. If that leaves a few too many, the first line is a header
    ("index,name") and is dropped: the reading that matches the matrix is the
    right one, and a mismatch is reported by the caller.
    """
    satirlar = ham.lstrip("\ufeff").splitlines()
    adlar = [a for satir in satirlar for a in _satirdan_adlar(satir)]
    if len(adlar) != n and satirlar:
        kirpik = [a for satir in satirlar[1:] for a in _satirdan_adlar(satir)]
        if len(kirpik) == n:
            return kirpik
    return adlar


def _ayirici(metin: str) -> str:
    bas = metin.split("\n", 1)[0]
    return "\t" if bas.count("\t") > bas.count(",") else ","


def _indeksler(etiketler: List[str], desen: str) -> List[int]:
    """Which atlas rows a mapping entry names."""
    out = []
    for i, e in enumerate(etiketler):
        if e == desen or (desen[-2:] not in ("_L", "_R")
                          and e in (desen + "_L", desen + "_R")):
            out.append(i)
    return out


def tabloyu_kur(etiketler: List[str], M: np.ndarray) -> Tuple[List[str], np.ndarray]:
    """Fold the atlas matrix into one Mozaik-region matrix.

    The matrices are probabilistic-tractography estimates and are not
    symmetric, so each pair is read in both directions and averaged: the
    atlas cannot tell a forward projection from a backward one, and claiming
    a direction it does not measure would be a made-up number.
    """
    ort = M.mean(axis=0)
    ort = 0.5 * (ort + ort.T)
    np.fill_diagonal(ort, 0.0)

    adlar = sorted(E.ESLESME)
    eksik = [a for a in adlar if not _indeksler(etiketler, E.ESLESME[a][0])]
    if eksik:
        raise SystemExit("Atlasta bulunamayan eslesme: " + ", ".join(eksik))

    idx = {a: sorted({i for d in E.ESLESME[a] for i in _indeksler(etiketler, d)})
           for a in adlar}
    T = np.zeros((len(adlar), len(adlar)))
    for i, a in enumerate(adlar):
        for j, b in enumerate(adlar):
            if i == j:
                continue
            blok = ort[np.ix_(idx[a], idx[b])]
            # a region standing for itself contributes nothing: the atlas
            # measures no self-connection and a zero would pull the mean down
            if set(idx[a]) == set(idx[b]):
                T[i, j] = 0.0
                continue
            T[i, j] = float(blok.mean())
    tepe = T.max()
    if tepe > 0:
        T = T / tepe
    return adlar, T


def yaz(adlar: List[str], T: np.ndarray, klasor: str) -> None:
    os.makedirs(klasor, exist_ok=True)
    yol = os.path.join(klasor, "aal_baglanti.csv")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("bolge," + ",".join(adlar) + "\n")
        for i, a in enumerate(adlar):
            f.write(a + "," + ",".join(f"{v:.6f}" for v in T[i]) + "\n")
    with open(os.path.join(klasor, "KAYNAK.md"), "w", encoding="utf-8") as f:
        f.write(f"""# aal_baglanti.csv nereden geldi

| | |
|---|---|
| Veri | {KAYNAK_ADI} |
| DOI | {KAYNAK_DOI} |
| Lisans | {KAYNAK_LISANS} |
| Atif | {KAYNAK_ATIF} |
| Uretim | `scripts/veri/aal_baglanti.py`, `.github/workflows/veri-cek.yml` |
| Denek | 88 saglikli yetiskin, AAL ROI_MNI_v4, 90 bolge |

Ham veri bu depoda degil. Buradaki tablo, 88 deneyin ortalamasinin iki yonde
ortalanmasiyla ve 90 atlas bolgesinin Mozaik toplulklarina katlanmasiyla
uretildi; degerler en buyuk hucreye gore 0-1 araliginda. Hangi atlas
bolgesinin hangi toplulugu temsil ettigi `scripts/veri/aal_eslesme.py`
icinde; atlasin karsilamadigi topluluklar orada `YOK` listesinde.

Tabloyu yeniden uretmek icin Actions'ta `veri-cek` is akisini elle calistir.
""")
    print(f"yazildi: {yol} ({len(adlar)} bolge)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cikti", default=os.path.join("mozaik", "veri"))
    ap.add_argument("--dugum", default=DUGUM)
    a = ap.parse_args()
    etiketler, M = veriyi_cek(a.dugum)
    print(f"{M.shape[0]} denek, {M.shape[1]} bolge indirildi")
    adlar, T = tabloyu_kur(etiketler, M)
    dolu = int((T > 0).sum())
    print(f"tablo {len(adlar)}x{len(adlar)}, dolu hucre {dolu}")
    yaz(adlar, T, a.cikti)


if __name__ == "__main__":
    main()
