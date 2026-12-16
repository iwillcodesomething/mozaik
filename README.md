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

## How Mozaik relates to NEST and Brian2

[NEST](https://www.nest-simulator.org) and [Brian2](https://briansimulator.org) are mature, open-source, well-documented spiking-network simulators with large user communities and a long publication record. They are general-purpose *engines*: you bring a model and they simulate it, NEST with a focus on very large networks on clusters and supercomputers, Brian2 with models written as equations and turned into fast generated code. Mozaik is not a competitor to either. It is one specific *model* with a small engine of its own, and its contribution sits on top of the simulation step:

| | NEST / Brian2 | Mozaik |
|---|---|---|
| What it is | General simulator engines for any spiking model | One whole-brain model plus the experiments that score it |
| Readability | Model code is the user's; engine is large and optimised | Each region and projection is a few readable lines in `skeleton.py`, with its anatomical source next to it; the engine is about 600 lines of NumPy (`mozaik/bio/engine.py`) |
| Validation | Engines are tested for numerical correctness; behavioural validation is left to each model | A fixed table of behavioural and physiological findings with pass rules frozen before results, a tuning group and a held-out group, re-run in CI on every change |
| Delivery | Python / C++ installations | Also exports the whole network into one offline HTML file that runs in a phone browser |

Where Mozaik does **less** than both:

- **Scale.** About 12 thousand neurons on one CPU core, against networks of millions of neurons and billions of synapses that NEST can run on supercomputers.
- **Neuron model detail.** One point-neuron model (Izhikevich) with four synapse types. NEST ships dozens of neuron and synapse models and Brian2 accepts arbitrary model equations; neither multi-compartment nor ion-channel-level detail is available in Mozaik.
- **Proven use.** NEST and Brian2 are used in many peer-reviewed studies by many groups. Mozaik has one maintainer, no outside users or publications yet, and its engine has not been cross-checked against a reference simulator.

## Architecture

The repository contains two models that share the same list of findings.

### 1. Biological layer (spiking network, `mozaik/bio/`)

Neuron counts per block are summed from `build_skeleton(scale=3)` (12,690 in total); arrows are excitatory or inhibitory projections between blocks; dotted arrows are neuromodulator read-outs that gate learning.

```mermaid
flowchart LR
  SEN["Sensory cue channels and auditory pathway<br/>thalamus, cortex, MGN, A1<br/>1,530 neurons"]
  PFC["Prefrontal<br/>PFC, right IFG, vmPFC (IL)<br/>1,140"]
  BG["Motor loop<br/>M1, striatum D1/D2/FSI, GPe, STN,<br/>GPi/SNr, motor thalamus<br/>2,280"]
  HPC["Hippocampus<br/>CA3, CA1 time cells<br/>3,180"]
  REW["Reward<br/>ventral striatum, ventral pallidum,<br/>lateral hypothalamus, VTA dopamine and GABA,<br/>relief cells<br/>930"]
  HB["Disappointment<br/>EP/GPh, lateral habenula, RMTg<br/>300"]
  AMY["Amygdala and stress<br/>BLA fear and per-cue extinction cells,<br/>CeA, ITC, PVN<br/>1,140"]
  CB["Cerebellum and inferior olive<br/>840"]
  NM["Neuromodulator nuclei<br/>LC, dorsal raphe, PPN, basal forebrain<br/>360"]
  EMP["Pain and empathy<br/>pain thalamus, S1, anterior insula,<br/>ACC/aMCC, STS face channels<br/>990"]

  SEN --> BG & PFC & AMY & HPC & CB
  PFC --> BG & AMY & NM & REW
  HPC --> REW & HB & AMY & PFC
  REW --> HB & PFC
  HB --> REW
  AMY --> REW & PFC & NM
  CB --> BG
  BG --> CB & NM
  NM --> PFC & BG & REW & HPC
  EMP -- "ACC → LHb (harm-avoidance tasks only)" --> HB
  REW -. "dopamine (da, da_eylem)" .-> BG
  NM -. "noradrenaline (ne)" .-> AMY
```

| Component | Implementation |
|---|---|
| Neurons | Izhikevich (2003) two-variable model, 0.5 ms half-steps, seven cell types in use (regular-spiking pyramidal, fast-spiking interneuron, thalamocortical, medium spiny, dopaminergic, tonic pacemaker for GPe/GPi/SNr, Purkinje-like) |
| Synapses | Conductance-based with reversal potentials; AMPA (5 ms), NMDA (100 ms, Mg²⁺ block, Jahr & Stevens 1990), GABA-A (10 ms), GABA-B (150 ms); a conduction delay per projection |
| Plasticity | Three-factor learning: pre/post coincidence writes an eligibility trace, and dopamine (reward pathways) or noradrenaline (amygdala fear pathway) converts it into weight change (Izhikevich 2007; Frémaux & Gerstner 2016). D1 synapses learn with dopamine, D2 synapses against it (Shen et al. 2008). Soft weight bounds. Hebbian learning on the empathy pathway |
| Neuromodulation | Dopamine is read out from the actual firing of the simulated VTA/SNc population, not set by a formula, with separate critic and actor read-outs; noradrenaline from the locus coeruleus population |
| Size (default, scale 3) | **12,690 neurons, about 1.36 million synapses, 74 populations, 248 projections** (counted from `build_skeleton(scale=3)` on the code in this branch; the earlier "10,950 neurons" figure predates the emotion-track regions) |
| Scaling rule | Fan-in grows with scale and weights are normalised by real in-degree, so resting rates and variability match the smaller 4,230-neuron network (`--olcek 1`) |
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

### Biological layer: 26 findings, 12 subjects per task

Measured on `main` in CI run [49910619974](https://github.com/iwillcodesomething/mozaik/actions/runs/49910619974) at commit `a24f966` (16 December 2026, after the fear-extinction circuit became part of the default brain and the resting-rate and reaction-time measurement fixes were merged). Full tables with every subject's value and interval are in the run summary.

| Track | Findings | Tuning group | Held-out group |
|---|---|---|---|
| Reward prediction error (dopamine) | V1-01 burst to unexpected reward, V1-02 shift to cue, V1-03 no response to fully expected reward, V1-04 dip at omission, V1-05 scaling with probability, V1-07 extinction | 4/6 | 3/6 |
| Choice and learning | V1-09 two-armed bandit, V1-10 reversal, V1-11 win-stay > lose-stay, V1-12 lose-shift in human range, V1-13 exploration decreases | 4/5 | 4/5 |
| Fear | V4-01a conditioning, V4-01b extinction | 2/2 | 2/2 |
| Response inhibition | V1-20 inhibition function, V1-21 failed-stop RT faster, V1-22 SSRT ~200 ms, V1-23 right IFG weakening slows stopping | 1/4 | 1/4 |
| E1 disappointment (lateral habenula) | E1-01 omission excites LHb, E1-02 reward cue silences LHb, E1-03 frustration effect (stronger response after an omitted reward) | 2/3 | 2/3 |
| E2 empathy for pain | E2-01 pained face drives insula and ACC but not S1, E2-02 own pain > other's pain, E2-03 low-empathy setting removes the learned response | 3/3 | 3/3 |
| E3 harm avoidance | E3-01 avoids the option that hurts a partner, E3-02 avoidance depends on the ACC → LHb link, E3-03 LHb fires selectively after harm | 1/3 | 2/3 |
| **Total** | | **17/26** | **17/26** |

Life-stage and sex findings (adolescent SSRT, adolescent fear extinction, adolescent reward signal, two oestradiol-phase extinction findings): **1/5** in both groups. Only the stronger adolescent reward signal passes. Weaker adolescent extinction (Y1-02) is not reproduced: in this brain adolescents and adults extinguish fear equally.

**Known weaknesses, stated plainly.** Harm avoidance is not reliable yet: in the last 20 trials the simulated subject still picks the option that hurts its partner 58% of the time in the tuning group and 42% in the held-out group, so E3-01 fails or is only partial, and the test that avoidance depends on the ACC → LHb link (E3-02) passes in the held-out group only. The habenula does respond selectively to the partner's pain in both groups (E3-03). The frustration effect (E1-03) points the right way but is far too small: responses after an omitted reward are 3–5 ms faster, against a 20 ms criterion. Exploration does not decrease with experience (V1-13). Stopping is slightly too fast (SSRT 157–164 ms, with intervals reaching below 150 ms) and does not slow reliably after right-IFG weakening (V1-23). Fear extinction now passes in both groups, but without the adolescent difference. Nineteen parameter groups are tuned for 26 findings, so a pass is limited evidence until that ratio falls below one.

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

### Environment variables

None is required. The code reads three optional ones:

| Variable | Default | Effect |
|---|---|---|
| `MOZAIK_OLCEK` | `3` | Network scale for the findings runner: `3` = 12,690 neurons, `1` = the 4,230-neuron network. `--olcek` overrides it |
| `MOZAIK_WORKERS` | all CPU cores | Number of parallel processes for the findings runner (one simulated subject per process) |
| `NPY_DISABLE_CPU_FEATURES` | unset | Set to `X86_V4,AVX512_ICL,AVX512_SPR` before starting Python to use NumPy's AVX2 code path, as CI does; needed only to reproduce CI numbers bit for bit |

`GITHUB_STEP_SUMMARY` is read only inside GitHub Actions, to print the tables into the run summary.

## Quickstart

Run a reduced version of every biological-layer experiment (one subject per task, shorter sessions, the 4,230-neuron network) and print the findings table:

```bash
python -m mozaik.bio.bulgular --quick --olcek 1 --out out/quick
```

This takes about 2–3 minutes on a 4-core machine and writes `out/quick/biyolojik.md` and `biyolojik.json` (table text is in Turkish; finding IDs match the table below). With one subject and short sessions the pass count is lower than in the full 12-subject measurement; it is a smoke test, not a result.

Run one simulated subject on one experiment (a two-armed bandit with 80% and 20% reward probability, 60 trials, the 4,230-neuron network; about 1 minute on one core):

```bash
MOZAIK_OLCEK=1 python -c "
from mozaik.bio.bulgular import bandit_subject
o = bandit_subject(seed=0, n_trials=60, reversal=False)
print(f\"better machine chosen in the last 20 trials: {o['last']:.0%}\")
print(f\"win-stay {o['ws']:.0%}, lose-shift {o['ls']:.0%}\")
"
```

With seed 0 this printed 75% for the better machine, 54% win-stay and 48% lose-shift in our run. Other seeds are other subjects and give other values.

Build the live brain page (the full 12,690-neuron network, every synapse included) and open it in any browser, offline:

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
| Cue-specific fear extinction learned through infralimbic and amygdala extinction cells instead of thresholds | On `main` and passing in both groups; the weaker extinction of adolescents (Y1-02) is not reproduced yet |
| Exploration that decreases with experience (V1-13) | Under investigation |
| Language track: infant-like word segmentation (D1) and word–object mapping (D2) from raw input, in more than one language, inside the main brain | D1 on `main` with its own findings job (4/5 in both groups, on Turkish, English and an invented language); D2 and the wiring into the main brain on draft branches |
| Synthetic consumer: price, risk and delay choices compared with loss aversion and hyperbolic discounting | Draft branch, first measurements |
| Python ↔ browser engine firing parity; real-time measurement on a phone | Synapse parity tested, firing parity pending |
| Connectivity from open atlas data; layered cortex | Human connectivity data (AAL90, Škoch et al. 2022) is in the repository. Using it directly as weights lowered the table, so it is off; it will serve as a starting estimate for links the literature does not pin down (draft #40) |
| Move the remaining formula-model findings to the spiking network; freeze the formula model | Planned |
| Scale phases: the 12-thousand-neuron brain must pass at least 20/26 in both groups before the 100-thousand-neuron phase | In progress (17/26 today) |
| Sleep and long-term consolidation | Planned |

## Contributing

Contributions are welcome, especially new findings, independent re-implementations of a measurement, and reviews of the anatomy.

- **Adding a finding:** cite the source, define the measured quantity and the numeric criterion, add the pass rule to `mozaik/bio/olcutler.py` *before* looking at the result, and record the reasoning as a new entry in [`docs/KARARLAR.md`](docs/KARARLAR.md).
- **Tuning:** any value chosen to make a result pass goes into `mozaik/validation/holdout.py` and must also be checked on the held-out group. Never tune on the held-out seeds.
- **Adding a region or pathway:** cite the anatomical source next to the projection; check that existing findings do not regress (CI turns red when a recorded pass fails).
- **Workflow:** one branch and one pull request per change; CI runs the unit tests, the affected validation suite and builds a preview of the live page for the branch. Code and commit messages are in English; the design documents in `docs/` are currently in Turkish, and English questions and issues are welcome.

### Contributing to open draft pull requests

Most work in progress lives on draft pull requests, one per experiment, each stacked on the branch it builds on. Every branch in this repository gets a preview release, `onizleme-<branch>`, with its result tables and its own live page. Open drafts whose work is not yet on `main`:

| PR | Topic | Where help is useful |
|---|---|---|
| [#11](https://github.com/iwillcodesomething/mozaik/pull/11), [#20](https://github.com/iwillcodesomething/mozaik/pull/20) | Earlier fear-extinction designs (a relief, omitted-shock dopamine signal), kept for comparison | Whether a relief signal adds anything to the infralimbic route now on `main` |
| [#21](https://github.com/iwillcodesomething/mozaik/pull/21), [#13](https://github.com/iwillcodesomething/mozaik/pull/13) | Exploration that decreases with experience (V1-13) | Mechanisms for declining choice noise |
| [#16](https://github.com/iwillcodesomething/mozaik/pull/16), [#18](https://github.com/iwillcodesomething/mozaik/pull/18), [#19](https://github.com/iwillcodesomething/mozaik/pull/19) | Language: word segmentation, wiring into the main brain, word–object mapping | Corpora in more languages; infant-study criteria |
| [#15](https://github.com/iwillcodesomething/mozaik/pull/15) | Synthetic consumer (price, risk and delay choices) | Criteria from loss-aversion and discounting studies |
| [#12](https://github.com/iwillcodesomething/mozaik/pull/12) | Python and browser engine parity | Firing-rate comparison between the two engines |
| [#40](https://github.com/iwillcodesomething/mozaik/pull/40) | Connection weights from measured human connectivity (measured, kept off) | Which projections fibre tracking under-counts; priors for links the literature does not pin down |

To contribute to one of them:

1. Comment on the pull request first, so the work is not done twice.
2. Fork the repository, branch from that pull request's branch (not from `main`) and open your pull request **against that branch**. CI runs the unit tests and the validation suites your change affects and writes the result tables into the run summary. Preview releases are built only for branches inside this repository, so a pull request from a fork gets its tables in the run summary instead.
3. If your change touches a finding, say in the description which rows of the table changed, in both groups, and link the CI run.
4. Draft pull requests are merged only after the maintainer's explicit approval, in the order of the stack.

## Documentation

All in Turkish, under `docs/`: [accuracy table](docs/DOGRULUK.md) · [decision log](docs/KARARLAR.md) · [roadmap](docs/YOL-HARITASI.md) · [biological layer](docs/BIYOLOJIK.md) · [realism assessment](docs/GERCEKCILIK.md) · [formula-model architecture](docs/MIMARI.md) · [data and licences](docs/VERI.md). Third-party data and its licences: [THIRD_PARTY.md](THIRD_PARTY.md).

## License

Mozaik is free software under the [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0). You may use, study, modify and redistribute it; if you distribute a modified version, or make one available to users over a network (for example as a web service), you must offer those users the complete corresponding source code under the same licence. See [LICENSE](LICENSE) for the full terms.

Data that comes from elsewhere keeps its own licence, listed with its attribution in [THIRD_PARTY.md](THIRD_PARTY.md). At present that is one table derived from the human structural connectivity matrices of Škoch et al., Scientific Data 9, 486 (2022), used under CC BY 4.0. No raw third-party data is redistributed here, and nothing is fetched while the brain runs.
