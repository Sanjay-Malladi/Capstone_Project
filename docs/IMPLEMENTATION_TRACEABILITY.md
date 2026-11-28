# InfraScope objective-to-implementation traceability

Project: **Cloud Infrastructure Sustainability Assessment for Adoption Decisions**

This traceability map reflects the current prototype code. It is not a substitute for supervisor approval, the project charter, or experimental results.

| Objective | Current implementation | Observable evidence | Status / gap |
|---|---|---|---|
| O1 — Validate problem, scope, evidence, and acceptance plan | Application explains scope and limitations; objective page exposes outstanding evidence | README, API docs, objective traceability page | In progress: attach frozen candidate list, approved acceptance criteria, and review sign-off |
| O2 — Characterise maintainer distribution and release history | GitHub contributor endpoint, recent commit sample, commit-author distribution, top share, HHI, release dates and average release gap | Analysis page, saved analysis JSON, Excel worksheets | Prototype implemented; run across frozen repositories and document sampling bias |
| O3 — Sustainability indicators independent of popularity | 0–100 transparent heuristic from contributor breadth, concentration, release volume and latest release recency; stars/forks excluded | Score component cards, `sustainability_score`, `score_components`, Excel Score Components worksheet | Prototype implemented; weights and thresholds require literature-based justification and freezing |
| O4 — Predict maintenance continuity for adoption decisions | Heuristic maps to higher/mixed/lower observed-continuity signal band | `continuity_band`, `prediction_status`, result UI | Exploratory only: not a trained model, probability, or validated prediction |
| O5 — Independently validate predictions | UI and validation plan explicitly track missing independent validation | Objectives page, validation CSV template, validation plan | Not complete until labelled independent/time-separated outcomes and metrics exist |

## Evidence collection checklist

For each candidate repository, preserve: canonical URL, collection timestamp, API sampling limits, raw/normalized metric snapshot, score component values, software version, and any missing-data notes. Keep the same evaluation rules across repositories. Do not treat popularity as sustainability ground truth.
