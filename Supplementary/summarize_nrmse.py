"""Rebuild the dataset-level NRMSE companion table from archived results."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def training_ranges():
    """Use the same target rows and float32 subtraction as run_experiment.py."""
    bounds = pd.read_csv(RESULTS / "temporal_boundaries.csv")
    last = bounds.loc[bounds.previous_block == "training"].set_index("dataset").last_eligible_target_row
    targets = {k: pd.read_csv(ROOT / (k + ".csv")).OT.to_numpy(dtype=np.float32)
               for k in ("ETTh1", "ETTh2", "ETTm1")}
    targets["ETTm1"] = targets["ETTm1"][1::4]
    # The entire training block lies inside the initial ETTh1 prefix.
    assert last["ETTSwitch"] < 12800
    targets["ETTSwitch"] = targets["ETTh1"]
    # Rebuild the shared synthetic prefix with the generator's original draw order.
    n = 12000
    rng = np.random.default_rng(7)
    t = np.arange(n)
    week = np.cos(2*np.pi*t/(24*7))
    signal = np.sin(2*np.pi*t/24) + 0.6*week + 0.25*rng.normal(size=n)
    for _ in range(3):
        rng.normal(size=n)  # Three load-channel draws precede the oil-temperature noise.
    base = 12 + 1.3*np.sin(2*np.pi*t/(24*60)) + 0.2*week
    # Training targets start at row 47. No regime changes occur in training.
    assert last["ControlledDrift"] < 9600
    assert pd.read_csv(RESULTS / "irregular_drift_schedules.csv").onset_row.min() >= 9600
    ot = base + 0.35*np.roll(base, 24) + 1.9*np.roll(signal, 24) + 0.22*rng.normal(size=n)
    targets["ControlledDrift"] = ot.astype(np.float32)
    ranges = {k: float(np.ptp(y[47:int(last[k])+1])) for k, y in targets.items()}
    ranges["IrregularDrift"] = ranges["ControlledDrift"]
    return ranges


def summarize():
    ranges = training_ranges()
    rows = []
    for scope, name in [
        ("primary", "metrics_by_dataset_seed"),
        ("matched_controls", "adaptation_controls_by_dataset_seed"),
        ("irregular_matched", "irregular_drift_metrics"),
        ("irregular_natural", "followup_natural_metrics"),
    ]:
        data = pd.read_csv(RESULTS / (name + ".csv"))
        if scope.startswith("irregular"):
            data["dataset"] = "IrregularDrift"
        for (dataset, model), group in data.groupby(["dataset", "model"], sort=False):
            scale = ranges[dataset]
            scores = group.RMSE.to_numpy() / max(scale, 1e-6)
            if not np.isfinite(scores).all():
                raise ValueError((dataset, model, "non-finite score"))
            if "NRMSE" in group:
                np.testing.assert_allclose(scores, group.NRMSE, atol=1e-12, rtol=1e-10)
            if scope.startswith("irregular"):
                assert len(group) == 100 and group.groupby("schedule_seed").model_seed.nunique().eq(20).all()
            rows.append(dict(dataset=dataset, scope=scope, model=model, n_runs=len(group),
                             train_target_range=scale, RMSE_mean=group.RMSE.mean(),
                             NRMSE_mean=scores.mean(),
                             NRMSE_std=scores.std(ddof=1) if len(group) > 1 else 0,
                             source_file=name + ".csv"))
    result = pd.DataFrame(rows)
    assert not result.duplicated(["scope", "dataset", "model"]).any()
    out = RESULTS / "nrmse_summary_by_dataset.csv"
    result.to_csv(out, index=False, float_format="%.12g", lineterminator="\n")
    print(f"Wrote {len(result)} rows to {out.name}")


if __name__ == "__main__":
    summarize()

