# Mozaik

*English · [Türkçe](README.tr.md)*

[![CI](https://github.com/iwillcodesomething/mozaik/actions/workflows/ci.yml/badge.svg)](https://github.com/iwillcodesomething/mozaik/actions/workflows/ci.yml)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)

**A modular, whole-brain spiking network that is scored, on every commit, against a fixed list of published neuroscience findings, with confidence intervals and a held-out group of simulated subjects.**

Mozaik builds a brain-scale *skeleton* from the literature alone: no brain scans, no connectome upload, no external APIs at runtime. Every major region is a population of spiking neurons, regions are wired along documented anatomical pathways, and behaviour (choosing, learning from reward, freezing to a tone, stopping an action, reacting to another's pain) has to emerge from that network. Success is measured by one number: **how many known experimental findings the system reproduces**, re-measured in GitHub Actions on every change.

## Why this project exists

Large-scale brain modelling usually sits at one of two ends. Detailed biophysical projects reconstruct a single circuit with great anatomical fidelity, but rarely produce whole-organism behaviour. Functional and deep-learning models produce behaviour, but are not built from neurons, pathways and neuromodulators that can be lesioned or drugged the way an experimental brain can.

Mozaik aims at the space in between, with three commitments that are uncommon in open brain-modelling code:

1. **One network, many experiments.** Reward learning, fear conditioning, response inhibition and social (empathy) tasks run on the *same* spiking network with the same parameters.
2. **A falsifiable scorecard.** Each finding has a citation, a numeric criterion and a pass rule on the 95% confidence interval across 12 simulated subjects. The rules are written down before results are seen and are not changed to make a finding pass. Findings that fail stay in the table, marked as failing.
3. **Tuning is declared and tested out of sample.** Every value chosen to hit a result is listed in [`mozaik/validation/holdout.py`](mozaik/validation/holdout.py) and the whole table is re-run on a separate group of subjects whose seeds were never used while tuning.

It is small enough to run on a free CI runner and, as a single offline HTML file, in a phone browser.

## What Mozaik is not

- **Not a copy of a human brain.** The human brain has about 86 billion neurons and no synapse-level wiring map. Mozaik's largest network has about 12 thousand model neurons; each one stands for a very large number of real cells. The most complete neuron-level whole-brain simulation today is of the fruit fly (about 140 thousand neurons).
- **Not a claim about experience.** The emotion track models *measurable correlates* (amygdala responses, habenula firing, insula responses to a pained face, avoidance in a choice task). Nothing in the model is claimed to feel anything.
- **Not a medical or psychological tool.** It is a research codebase.
- **Not finished.** By its own five-point definition of "working" (see [Validation](#validation)), Mozaik does not work yet. The numbers below say how far it is.

## Architecture

The repository contains two models that share the same list of findings.

### 1. Biological layer (spiking network, `mozaik/bio/`)

| Component | Implementation |
|---|---|
| Neurons | Izhikevich (2003) two-variable model, 0.5 ms half-steps, seven cell types in use (regular-spiking pyramidal, fast-spiking interneuron, thalamocortical, medium spiny, dopaminergic, tonic pacemaker for GPe/GPi/SNr, Purkinje-like) |
| Synapses | Conductance-based with reversal potentials; AMPA (5 ms), NMDA (100 ms, Mg²⁺ block, Jahr & Stevens 1990), GABA-A (10 ms), GABA-B (150 ms); a conduction delay per projection |
| Plasticity | Three-factor learning: pre/post coincidence writes an eligibility trace, and dopamine (reward pathways) or noradrenaline (amygdala fear pathway) converts it into weight change (Izhikevich 2007; Frémaux & Gerstner 2016). D1 synapses learn with dopamine, D2 synapses against it (Shen et al. 2008). Soft weight bounds. Hebbian learning on the empathy pathway |
| Neuromodulation | Dopamine is read out from the actual firing of the simulated VTA/SNc population, not set by a formula, with separate critic and actor read-outs; noradrenaline from the locus coeruleus population |
| Size (default, scale 3) | **12,030 neurons, about 1.30 million synapses, 65 populations, 211 projections** (counted from `build_skeleton(scale=3)` on the code in this branch; the earlier "10,950 neurons" figure predates the emotion-track regions) |
| Scaling rule | Fan-in grows with scale and weights are normalised by real in-degree, so resting rates and variability match the smaller 3,650-neuron network (`--olcek 1`) |
| Engine | All neurons of all populations live in global NumPy arrays; spikes are delivered event by event through a ring buffer (one vectorised scatter per 1 ms step) |
| Reproducibility | Per-population random streams (adding a population does not reshuffle the others); CI pins NumPy's AVX2 code path because AVX-512 rounding changed spiking results across runners; result files record the compute path and merging refuses mixed paths |
| Life stages and sex | One growth schedule (infant, adolescent, adult snapshots of the same brain) and female/male settings drawn as overlapping distributions, limited to replicated average effect sizes |
| Browser engine | `python -m mozaik.bio.canli` exports every neuron and synapse into one HTML file; a JavaScript copy of the engine runs it live, offline |

**Regions and circuits.** Sensory thalamus and sensory cortex; auditory thalamus (MGN) and auditory cortex; prefrontal, motor and right inferior frontal cortex; motor thalamus; striatum (D1, D2, fast-spiking interneurons) with direct, indirect and hyperdirect pathways (GPe, arkypallidal cells, GPi/SNr, subthalamic nucleus), one channel per action; ventral striatum and ventral pallidum; VTA/SNc dopamine and VTA GABA neurons; lateral habenula, RMTg and the habenula-projecting pallidum (EP/GPh); lateral hypothalamus; hippocampus (CA3, CA1 time cells); basolateral and central amygdala and intercalated cells; vmPFC (infralimbic); hypothalamic PVN (stress output); cerebellum (granule, Purkinje, deep nuclei, inferior olive); locus coeruleus, dorsal raphe, pedunculopontine nucleus, basal forebrain; pain thalamus, primary somatosensory cortex, anterior insula, anterior/mid cingulate and superior temporal sulcus face channels. Every projection carries its anatomical source in [`mozaik/bio/skeleton.py`](mozaik/bio/skeleton.py).

Key mechanisms: dopamine follows the temporal-difference error because hippocampal time cells teach VTA GABA neurons when reward is due; omitted reward drives the lateral habenula → RMTg → VTA route; a motor efference copy marks the chosen action channel so only it is credited; fear is learned only when a shock-evoked noradrenaline burst opens amygdala plasticity; a pained face drives insula and cingulate after it has been paired with one's own pain, and an empathy trait parameter scales that learning.

### 2. Formula model (`mozaik/regions/`, `circuits/`, `tasks/`)

The first version (V1–V4): 15 regions written as algorithmic models (TD error, softmax choice, episodic memory matrices, fear and extinction weights, an HPA-axis cortisol cascade), connected by 87 cited pathways. It contains no neurons. It is kept as a reference and as the target that the biological layer has to re-earn finding by finding.

### Repository layout

```
mozaik/
  bio/            spiking engine, whole-brain skeleton, tasks, findings runner,
                  frozen pass rules (olcutler.py), life stages, live page (canli/)
  core/           formula model: brain loop, connectome, neuromodulators
  regions/<name>/ formula-model regions, each with model.py and its own tests
  circuits/       formula-model wiring per version (v1–v4)
  tasks/          formula-model behavioural tasks
  validation/     findings V1–V4, report generator, tuned-parameter registry (holdout.py)
  demo/           pre-computed experiment page (formula model)
tests/            unit, reproducibility and findings tests
docs/             accuracy table, decision log, roadmap, design notes (Turkish)
.github/workflows/ci.yml   tests, both validation suites, live page, preview releases
```

## Validation

**Method.** A finding enters the table with its source, a measured quantity, a criterion, and a pass rule on the 95% confidence interval across subjects ([`mozaik/bio/olcutler.py`](mozaik/bio/olcutler.py), frozen on 13 December 2026 before the first 12-subject results). If the mean meets the criterion but the interval does not, the finding is *partial*. Every tuned value is listed in `holdout.py`; the *held-out* group repeats every experiment with all seeds shifted by 1,000,003 (new simulated subjects, trial orders and noise). A finding recorded as passing that later fails turns CI red.

### Biological layer: 25 findings, 12 subjects per task

Measured in CI run [49532963303](https://github.com/iwillcodesomething/mozaik/actions/runs/49532963303) on commit `ef095b6`, the emotion-track branch now under review for `main` (PR #24). Full tables with every subject's value and interval are attached to that branch's preview release.

| Track | Findings | Tuning group | Held-out group |
|---|---|---|---|
| Reward prediction error (dopamine) | V1-01 burst to unexpected reward, V1-02 shift to cue, V1-03 no response to fully expected reward, V1-04 dip at omission, V1-05 scaling with probability, V1-07 extinction | 4/6 | 3/6 |
| Choice and learning | V1-09 two-armed bandit, V1-10 reversal, V1-11 win-stay > lose-stay, V1-12 lose-shift in human range, V1-13 exploration decreases | 2/5 | 4/5 |
| Fear | V4-01a conditioning, V4-01b extinction | 1/2 | 0/2 |
| Response inhibition | V1-20 inhibition function, V1-21 failed-stop RT faster, V1-22 SSRT ~200 ms, V1-23 right IFG weakening slows stopping | 1/4 | 1/4 |
| E1 disappointment (lateral habenula) | E1-01 omission excites LHb, E1-02 reward cue silences LHb | 2/2 | 2/2 |
| E2 empathy for pain | E2-01 pained face drives insula and ACC but not S1, E2-02 own pain > other's pain, E2-03 low-empathy setting removes the learned response | 3/3 | 3/3 |
| E3 harm avoidance | E3-01 avoids the option that hurts a partner, E3-02 avoidance depends on the ACC → LHb link, E3-03 LHb fires selectively after harm | 1/3 | 2/3 |
| **Total** | | **14/25** | **15/25** |

Life-stage and sex findings (adolescent SSRT, adolescent fear extinction, adolescent reward signal, two oestradiol-phase extinction findings): **1/5** in both groups. Only the adolescent reward-signal finding passes.

**Known weaknesses, stated plainly.** Fear extinction is not yet learned by a real mechanism (infralimbic weights barely change; a redesign is in progress). Exploration does not decrease with experience (V1-13). Stopping is too fast (SSRT ≈ 150 ms) and does not slow reliably after right-IFG weakening. In the held-out group, fear conditioning itself (V4-01a) currently fails. Sixteen parameter groups are tuned for 25 findings, so a pass is limited evidence until that ratio falls below one.

### Formula model: 71 of 76 findings

On `main` the formula model reproduces **71 of 76 tested findings** across reward, arousal and attention, memory and emotion (V1–V4); 19 of its 20 tuned findings also pass on the held-out group. The full table, with sources and plots, is generated into [`docs/DOGRULUK.md`](docs/DOGRULUK.md) and [`docs/rapor/`](docs/rapor).

### The "working" scorecard

Mozaik is called *working* only when all five hold: (1) one brain: all findings on the same network and settings; (2) 12+ subjects and interval rules (met); (3) passing on held-out subjects with fewer tuned values than findings (partial); (4) Python and browser engines agree within 5% per population (synapse lists match; firing comparison pending); (5) real time on a phone (not yet measured on device). Details and current status: [`docs/DOGRULUK.md`](docs/DOGRULUK.md).

## Installation

Requirements: Python **3.12 or newer** (the pinned NumPy 2.5.3 and SciPy 1.18.1 need it; CI uses 3.13) and git. No GPU, no network access at runtime.

```bash
git clone https://github.com/iwillcodesomething/mozaik.git
cd mozaik
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Quickstart

Run a reduced version of every biological-layer experiment (one subject per task, shorter sessions, the 3,650-neuron network) and print the findings table:

```bash
python -m mozaik.bio.bulgular --quick --olcek 1 --out out/quick
```

This takes about 3 minutes on a 4-core machine and writes `out/quick/biyolojik.md` and `biyolojik.json` (table text is in Turkish; finding IDs match the table below). With one subject and short sessions the pass count is lower than in the full 12-subject measurement (10/25 in our run); it is a smoke test, not a result.

Build the live brain page (the full 12,030-neuron network, every synapse included) and open it in any browser, offline:

```bash
python -m mozaik.bio.canli --out out/live   # writes out/live/mozaik-canli.html (~3.4 MB, about 2.5 min on one core)
```

In the page you pick a task (two-armed bandit, fear conditioning, free mode), watch neurons and dopamine live, lesion a region or change dopamine release. A pre-built copy is attached to the [`deneme-sayfasi` release](https://github.com/iwillcodesomething/mozaik/releases/tag/deneme-sayfasi), rebuilt on every push to `main`.

### Full measurements

```bash
python -m pytest -q                                          # unit, reproducibility and findings tests
python -m mozaik.bio.bulgular --denek 12 --out out/bio       # biological layer, tuning group (hours on one machine)
python -m mozaik.bio.bulgular --denek 12 --ayri-grup --out out/bio-heldout
python -m mozaik.bio.evre_bulgular --denek 12 --out out/stages
python -m mozaik.validation --out out/report                  # formula model, 76 findings
python -m mozaik.demo --out out/demo                         # formula-model experiment page
```

For results comparable to CI, set `NPY_DISABLE_CPU_FEATURES="X86_V4,AVX512_ICL,AVX512_SPR"` (see the note at the top of [`ci.yml`](.github/workflows/ci.yml)). CI splits the 12-subject runs over 18 runners with `--parca i/n` and merges them with `--birlestir`.

## Roadmap

The single ordered roadmap is in [`docs/YOL-HARITASI.md`](docs/YOL-HARITASI.md). Next steps, in order of dependence:

| Step | Status |
|---|---|
| Fear extinction learned through a relief (omitted-shock) dopamine signal instead of thresholds | Redesign experiments on draft branches |
| Exploration that decreases with experience (V1-13) | Under investigation |
| Language track: infant-like word segmentation (D1) and word–object mapping (D2) from raw input, in more than one language, inside the main brain | On draft branches, not yet in the scored table |
| Synthetic consumer: price, risk and delay choices compared with loss aversion and hyperbolic discounting | Draft branch, first measurements |
| Python ↔ browser engine firing parity; real-time measurement on a phone | Synapse parity tested, firing parity pending |
| Connectivity from atlas data instead of hand-set strengths; layered cortex | Planned |
| Move the remaining formula-model findings to the spiking network; freeze the formula model | Planned |
| Sleep and long-term consolidation; larger networks (50–100 thousand neurons on CI) | Planned |

## Contributing

Contributions are welcome, especially new findings, independent re-implementations of a measurement, and reviews of the anatomy.

- **Adding a finding:** cite the source, define the measured quantity and the numeric criterion, add the pass rule to `mozaik/bio/olcutler.py` *before* looking at the result, and record the reasoning as a new entry in [`docs/KARARLAR.md`](docs/KARARLAR.md).
- **Tuning:** any value chosen to make a result pass goes into `mozaik/validation/holdout.py` and must also be checked on the held-out group. Never tune on the held-out seeds.
- **Adding a region or pathway:** cite the anatomical source next to the projection; check that existing findings do not regress (CI turns red when a recorded pass fails).
- **Workflow:** one branch and one pull request per change; CI runs the unit tests, the affected validation suite and builds a preview of the live page for the branch. Code and commit messages are in English; the design documents in `docs/` are currently in Turkish, and English questions and issues are welcome.

## Documentation

All in Turkish, under `docs/`: [accuracy table](docs/DOGRULUK.md) · [decision log](docs/KARARLAR.md) · [roadmap](docs/YOL-HARITASI.md) · [biological layer](docs/BIYOLOJIK.md) · [realism assessment](docs/GERCEKCILIK.md) · [formula-model architecture](docs/MIMARI.md) · [data and licences](docs/VERI.md).

## License

Mozaik is free software under the [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0). You may use, study, modify and redistribute it; if you distribute a modified version, or make one available to users over a network (for example as a web service), you must offer those users the complete corresponding source code under the same licence. See [LICENSE](LICENSE) for the full terms.
