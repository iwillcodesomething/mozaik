# Claude for Open Source: draft answers

*Prepared on 15 December 2026, numbers updated on 16 December 2026 for the application form. The maintainer reviews and submits the form; nothing here has been submitted. Every number below can be checked in this repository; the biological-layer results are from CI run [49668903808](https://github.com/iwillcodesomething/mozaik/actions/runs/49668903808) on `main` at commit `d286492`.*

## The project's reach and impact

Mozaik is a young project, and its reach today is small: it was made public on 13 December 2026 under AGPL-3.0, it has one maintainer, one star, no forks, no outside contributors and no publications yet. What it offers is a way of building brain models that can be checked by anyone.

It is a whole-brain spiking network built only from published anatomy and physiology: 12,030 Izhikevich neurons, about 1.32 million conductance-based synapses, 65 populations and 215 projections, each projection with its literature source next to it in the code. Reward learning, fear conditioning, response inhibition, disappointment, empathy for pain and a harm-avoidance task all run on the same network with the same parameters (in the harm-avoidance task the habenula already signals the partner's pain, but choices do not change yet). Behaviour has to emerge from spikes and dopamine-gated plasticity.

The project is scored against 26 published findings, with pass rules frozen before results, 12 simulated subjects per task and 95% confidence intervals. Every tuned value is declared, and the whole table is re-run on a held-out group of subjects never used for tuning. Today 15 of 26 findings pass in the tuning group and 14 of 26 in the held-out group; failing findings stay in the table. CI re-measures everything on every change.

The whole network also exports into one offline HTML file that runs in a phone browser, so students and teachers can watch dopamine and lesion regions without installing anything. The intended impact is a small, transparent and honestly scored reference model that others can extend, reproduce or refute.

## How will you use the subscription

Mozaik is developed with Claude Code: 58 of the 64 commits on the current development branch were written by Claude under the maintainer's direction, and every design choice is recorded with its reason in a decision log (107 entries so far). By design, all building, testing and measurement happens in GitHub Actions; Claude Code writes the code, opens a draft pull request per experiment, reads the CI tables and reports what passed and what failed.

The subscription would go to the next steps of the public roadmap (`docs/YOL-HARITASI.md`), each as its own draft pull request with the findings table re-measured in CI:

1. Fear extinction learned through a real amygdala and infralimbic mechanism instead of thresholds (currently partial in both groups).
2. Harm avoidance that actually changes choices (the avoidance findings do not pass yet), and exploration that decreases with experience.
3. Firing-rate parity between the Python engine and the browser engine, and a real-time measurement on a phone.
4. Connectivity taken from atlas data instead of hand-set strengths, and moving the remaining findings of the older formula model onto the spiking network.
5. English translations of the design documents, which are currently in Turkish, so that outside reviewers can check the anatomy and the pass rules.

Claude Code would also be used to review each pull request against the project's rules: no tuning on held-out seeds, pass rules written before results, and every number in the documentation taken from a CI run.
