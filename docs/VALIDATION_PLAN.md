# O5 — Independent validation plan (work remaining)

O5 is **not complete** in the current prototype. This plan describes the evidence needed before reporting predictive performance in a conference paper.

1. **Define the target first.** Specify an observable maintenance-continuity outcome and prediction horizon before examining evaluation outcomes. Examples must be operationalized with evidence and a documented cut-off date.
2. **Freeze a candidate cohort.** Record inclusion/exclusion rules, repository URLs, repository type, observation window, and the date each snapshot was collected.
3. **Prevent leakage.** Use time-separated snapshots or a held-out cohort. Do not let information after the prediction cut-off influence predictors for that case.
4. **Create ground-truth labels.** Document the evidence source and label adjudication process; retain ambiguous/unlabelled cases rather than silently guessing.
5. **Choose a baseline.** Compare the proposed method with a simple, clearly specified baseline. Keep the heuristic score as a baseline until a model is trained and justified.
6. **Pre-register metrics.** For binary labels, consider precision, recall, F1, balanced accuracy, confusion matrix, and calibration only if probability outputs exist. Report class balance and confidence intervals where feasible.
7. **Run error analysis.** Inspect false positives/negatives, repository categories, missing-data effects, and sensitivity to score weights/thresholds.
8. **Make results reproducible.** Version the data snapshot, code revision, feature definitions, split seed/date, model settings, and metric calculation.
9. **Report limitations.** Discuss selection bias, right-censoring, API sampling limits, changing repository ownership, and the difference between public activity and actual maintenance capacity.

The included CSV file downloaded from the Objectives Implementation page is a planning template only. It contains no validated labels and cannot produce a valid accuracy claim by itself.
