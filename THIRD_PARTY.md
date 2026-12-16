# Third-party data

Mozaik's own code is licensed under the AGPL-3.0 (see [LICENSE](LICENSE)).
This file lists data that comes from somewhere else, together with the licence
it arrives under. A table listed here keeps its own licence; the AGPL-3.0 does
not replace it.

Three rules hold for every entry:

* Nothing is fetched while the brain runs. A data set is downloaded once, by
  the `veri-cek` job in GitHub Actions, and only the small derived table is
  committed.
* No raw data is redistributed. What the repository carries is a table built
  from the source, together with the script that builds it and the source's
  version, so anyone can reproduce it from the original.
* Only sources whose licence allows redistribution alongside the AGPL-3.0 are
  used. A source that forbids redistribution, or allows it for
  non-commercial use only, is not added, however useful it is.

## Data sets in the repository

### `mozaik/veri/aal_baglanti.csv` — human structural connectivity

* **Derived from:** structural connectivity matrices of 88 healthy adults,
  AAL parcellation (ROI_MNI_v4), 90 regions.
* **Source:** Škoch, A., Rehák Bučková, B., Mareš, J., Tintěra, J., Sanda, P.,
  Jajcay, L., Horáček, J., Španiel, F. & Hlinka, J. *Human brain structural
  connectivity matrices – ready for modelling.* Scientific Data **9**, 486
  (2022). <https://doi.org/10.1038/s41597-022-01596-9>
* **Data:** Open Science Framework, <https://doi.org/10.17605/OSF.IO/YW5VF>
* **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0),
  <https://creativecommons.org/licenses/by/4.0/>
* **What is kept:** one matrix of relative connection strengths between the
  Mozaik populations the parcellation covers, scaled to its largest cell. The
  88 subject matrices, and the diffusion images behind them, stay outside the
  repository.
* **Built by:** `scripts/veri/aal_baglanti.py`, run by
  `.github/workflows/veri-cek.yml`. The mapping from atlas regions to Mozaik
  populations is `scripts/veri/aal_eslesme.py`.

## Sources that may be used later

* **Julich-Brain cytoarchitectonic maps (EBRAINS).** Released under CC BY-SA
  4.0, which allows redistribution, so a derived table from it could be added.
  Share-alike applies: such a table would carry CC BY-SA 4.0 itself, stated
  here and beside the file, and the AGPL-3.0 code around it is unaffected.
  Not used yet: it is a parcellation of cortical areas, and the first thing
  Mozaik needed was connection strengths between regions.

## Sources considered and not used

* **Allen Institute mouse connectivity atlas.** Its terms of use permit use
  and redistribution for research and other non-commercial purposes only, and
  the data carries no Creative Commons licence. That cannot be redistributed
  inside an AGPL-3.0 repository, so none of it is here. It remains the most
  complete directed region-to-region data available for any mammal, which is
  exactly what diffusion MRI cannot give, so the gap is a real one.
* **Human Connectome Project.** Requires a data use agreement, so it is not
  downloaded without the project owner's decision.
