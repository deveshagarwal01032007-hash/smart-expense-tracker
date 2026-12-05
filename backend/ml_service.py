import calendar
from functools import lru_cache
from pathlib import Path
import joblib
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
ML_DIR = ROOT_DIR / "ml"

FEATURE_COLS = [
    "day_of_month",
    "days_remaining",
    "cumulative_spend",
    "tx_count",
    "avg_daily_spend",
    "pace_projection",
]


@lru_cache(maxsize=1)
def get_categorizer():
    model_path = ML_DIR / "categorizer_model.joblib"
    return joblib.load(model_path)


@lru_cache(maxsize=1)
def get_forecaster():
    model_path = ML_DIR / "forecaster_model.joblib"
    return joblib.load(model_path)


def predict_category(description: str) -> dict:
    model = get_categorizer()
    probs = model.predict_proba([description])[0]
    classes = model.classes_

    prob_map = {
        str(label): round(float(prob), 4)
        for label, prob in sorted(
            zip(classes, probs), key=lambda item: item[1], reverse=True
        )
    }
    best_category = next(iter(prob_map))
    best_confidence = prob_map[best_category]

    return {
        "description": description,
        "predicted_category": best_category,
        "confidence": best_confidence,
        "all_probabilities": prob_map,
    }


def predict_month_end_spend(
    year: int,
    month: int,
    day_of_month: int,
    cumulative_spend: float,
    tx_count: int,
) -> dict:
    days_in_month = calendar.monthrange(year, month)[1]
    safe_day = max(1, min(day_of_month, days_in_month))
    days_remaining = days_in_month - safe_day

    if tx_count == 0 or cumulative_spend <= 0:
        return {
            "year_month": f"{year:04d}-{month:02d}",
            "day_of_month": safe_day,
            "days_in_month": days_in_month,
            "spent_so_far": 0.0,
            "tx_count_so_far": 0,
            "projected_month_end": 0.0,
            "expected_remaining": 0.0,
        }

    avg_daily = cumulative_spend / safe_day
    pace_proj = avg_daily * days_in_month

    features_df = pd.DataFrame(
        [
            {
                "day_of_month": safe_day,
                "days_remaining": days_remaining,
                "cumulative_spend": cumulative_spend,
                "tx_count": tx_count,
                "avg_daily_spend": avg_daily,
                "pace_projection": pace_proj,
            }
        ],
        columns=FEATURE_COLS,
    )

    forecaster = get_forecaster()
    raw_pred = float(forecaster.predict(features_df)[0])
    projected = max(cumulative_spend, round(raw_pred, 2))
    remaining = max(0.0, round(projected - cumulative_spend, 2))

    return {
        "year_month": f"{year:04d}-{month:02d}",
        "day_of_month": safe_day,
        "days_in_month": days_in_month,
        "spent_so_far": round(cumulative_spend, 2),
        "tx_count_so_far": tx_count,
        "projected_month_end": projected,
        "expected_remaining": remaining,
    }