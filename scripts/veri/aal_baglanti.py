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
from typing import List, Optional, Tuple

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
    etiketler = _etiketleri_ayikla(ham)
    print(f"{len(etiketler)} etiket ayiklandi:")
    for i, ad in enumerate(etiketler, 1):
        print(f"  {i:3d} {ad}")
    if M.shape[1] != len(etiketler):
        raise SystemExit(
            f"Etiket sayisi {len(etiketler)} matris boyutu {M.shape[1]} ile uyusmuyor."
        )
    return etiketler, M


def _etiketleri_ayikla(ham: str) -> List[str]:
    """The region names in matrix order, read from the atlas label file.

    The published file is "ROI number;ROI name" with one numbered line per
    region and a name that contains spaces ("1;L Precentral Gyrus"), so the
    line is split on its separator and the field after the number is kept
    whole. A header line, whose first field is not a number, is dropped, and a
    file that lists only names with no numbers is read as it stands.
    """
    satirlar = [s for s in ham.lstrip("\ufeff").splitlines() if s.strip()]
    if not satirlar:
        return []
    ayirici = ";" if ";" in satirlar[0] else ("\t" if "\t" in satirlar[0] else ",")
    adlar: List[str] = []
    for satir in satirlar:
        alanlar = [a.strip().strip('"').strip("'") for a in satir.split(ayirici)]
        alanlar = [a for a in alanlar if a]
        if not alanlar:
            continue
        if len(alanlar) == 1:
            if not re.fullmatch(r"[0-9]+", alanlar[0]):
                adlar.append(alanlar[0])
            continue
        if re.fullmatch(r"[0-9]+", alanlar[0]):
            adlar.append(alanlar[1])          # "1;L Precentral Gyrus"
        # otherwise the line is a header and is dropped
    return adlar


def _ayirici(metin: str) -> str:
    bas = metin.split("\n", 1)[0]
    return "\t" if bas.count("\t") > bas.count(",") else ","


# The mapping in aal_eslesme.py names regions the way the literature does
# (Precentral, Frontal_Sup, Amygdala), while this dataset writes them out in
# full ("L Precentral Gyrus"). The two vocabularies meet here, in the script
# that owns the dataset, so the mapping itself stays readable to anyone who
# knows the atlas. The order of the ninety rows is the atlas's own, so an
# entry is checked against the name at its place rather than trusted blindly.
AD_KARSILIK = {
    "Precentral": "Precentral Gyrus",
    "Frontal_Sup": "Superior Frontal Gyrus",
    "Frontal_Mid": "Middle Frontal Gyrus",
    "Frontal_Inf_Oper": "IFG (p. Opercularis)",
    "Frontal_Inf_Tri": "IFG (p. Triangularis)",
    "Supp_Motor_Area": "Posterior-Medial Frontal",
    "Frontal_Sup_Medial": "Superior Medial Gyrus",
    "Frontal_Med_Orb": "Mid Orbital Gyrus",
    "Rectus": "Rectal Gyrus",
    "Insula": "Insula Lobe",
    "Cingulum_Ant": "Cingulum Ant",
    "Hippocampus": "Hippocampus",
    "ParaHippocampal": "ParaHippocampal Gyrus",
    "Amygdala": "Amygdala",
    "Postcentral": "Postcentral Gyrus",
    "Caudate": "Caudate Nucleus",
    "Putamen": "Putamen",
    "Pallidum": "Pallidum",
    "Thalamus": "Thalamus",
    "Heschl": "Heschls Gyrus",
    "Temporal_Sup": "Superior Temporal Gyrus",
    "Temporal_Mid": "Middle Temporal Gyrus",
}


def _indeksler(etiketler: List[str], desen: str) -> List[int]:
    """Which atlas rows a mapping entry names."""
    taban, yarim = desen, ("L", "R")
    if desen[-2:] in ("_L", "_R"):
        taban, yarim = desen[:-2], (desen[-1],)
    uzun = AD_KARSILIK.get(taban)
    aranan = {f"{y} {uzun}" for y in yarim} if uzun else set()
    aranan |= {desen} | {f"{desen}_{y}" for y in yarim}
    return [i for i, e in enumerate(etiketler) if e in aranan]


def _yarim(etiket: str) -> Optional[str]:
    """Which side of the brain a label names, as the atlas writes it."""
    bas = etiket.split(" ", 1)[0]
    return bas if bas in ("L", "R") else None


def tabloyu_kur(etiketler: List[str], M: np.ndarray) -> Tuple[List[str], np.ndarray]:
    """Fold the atlas matrix into one Mozaik-region matrix.

    The matrices are probabilistic-tractography estimates and are not
    symmetric, so each pair is read in both directions and averaged: the
    atlas cannot tell a forward projection from a backward one, and claiming
    a direction it does not measure would be a made-up number.

    A pair is read within each hemisphere. A Mozaik region usually stands for
    the left and the right copy of an atlas region, so the block for two of
    them holds two same-side cells and two opposite-side ones; fibre tracking
    scores a path between two regions that are not each other's mirror and sit
    on opposite sides at nearly zero, so averaging all four halves the number
    or worse. The anterior insula and the anterior cingulate are connected in
    every human study and this is what pushed their cell to a hundredth of the
    table's top. Where a region is one-sided, such as the right inferior
    frontal gyrus, the opposite-side cells are all there is and the whole
    block is read (KARARLAR #124).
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
    yan = [_yarim(e) for e in etiketler]
    T = np.zeros((len(adlar), len(adlar)))
    for i, a in enumerate(adlar):
        for j, b in enumerate(adlar):
            if i == j:
                continue
            # a region standing for itself contributes nothing: the atlas
            # measures no self-connection and a zero would pull the mean down
            if set(idx[a]) == set(idx[b]):
                T[i, j] = 0.0
                continue
            ayni = [(x, y) for x in idx[a] for y in idx[b]
                    if yan[x] == yan[y] and yan[x] is not None]
            if ayni:
                T[i, j] = float(np.mean([ort[x, y] for x, y in ayni]))
            else:
                T[i, j] = float(ort[np.ix_(idx[a], idx[b])].mean())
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
