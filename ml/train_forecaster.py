import calendar
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FEATURE_COLS = [
    "day_of_month",
    "days_remaining",
    "cumulative_spend",
    "tx_count",
    "avg_daily_spend",
    "pace_projection",
]


def build_daily_snapshots(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    snapshot_rows = []
    partial_months = []

    for (year, month), group in df.groupby(["year", "month"], sort=True):
        days_in_month = calendar.monthrange(year, month)[1]
        min_day = group["day"].min()
        max_day = group["day"].max()

        # Only use complete months for training/evaluation
        is_complete = (min_day <= 3) and (max_day >= 26)
        month_total = group["amount"].sum()

        if not is_complete:
            partial_months.append((year, month, group, days_in_month))
            continue

        for d in range(1, days_in_month + 1):
            so_far = group[group["day"] <= d]
            cum_spend = so_far["amount"].sum()
            tx_count = len(so_far)
            avg_daily = cum_spend / d
            pace_proj = avg_daily * days_in_month

            snapshot_rows.append(
                {
                    "year_month": f"{year:04d}-{month:02d}",
                    "day_of_month": d,
                    "days_remaining": days_in_month - d,
                    "cumulative_spend": cum_spend,
                    "tx_count": tx_count,
                    "avg_daily_spend": avg_daily,
                    "pace_projection": pace_proj,
                    "month_total": month_total,
                }
            )

    snapshots_df = pd.DataFrame(snapshot_rows)

    # Also build a snapshot for the latest ongoing month to preview a live forecast
    latest_df = pd.DataFrame()
    if partial_months:
        year, month, group, days_in_month = partial_months[-1]
        current_day = int(group["day"].max())
        cum_spend = float(group["amount"].sum())
        tx_count = int(len(group))
        avg_daily = cum_spend / current_day
        latest_df = pd.DataFrame(
            [
                {
                    "year_month": f"{year:04d}-{month:02d}",
                    "day_of_month": current_day,
                    "days_remaining": days_in_month - current_day,
                    "cumulative_spend": cum_spend,
                    "tx_count": tx_count,
                    "avg_daily_spend": avg_daily,
                    "pace_projection": avg_daily * days_in_month,
                }
            ]
        )

    return snapshots_df, latest_df


def main():
    ml_dir = Path(__file__).resolve().parent
    data_path = ml_dir / "transactions_sample.csv"
    model_path = ml_dir / "forecaster_model.joblib"

    df = pd.read_csv(data_path)
    snapshots, latest_partial = build_daily_snapshots(df)

    months = sorted(snapshots["year_month"].unique())
    print(f"Complete months found for training/testing: {months}")

    # Time-based split: train on earlier months, test on the latest complete month
    test_month = months[-1]
    train_df = snapshots[snapshots["year_month"] != test_month]
    test_df = snapshots[snapshots["year_month"] == test_month]

    X_train, y_train = train_df[FEATURE_COLS], train_df["month_total"]
    X_test, y_test = test_df[FEATURE_COLS], test_df["month_total"]

    model = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("regressor", Ridge(alpha=10.0)),
        ]
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    actual_total = y_test.iloc[0]
    print(f"\nHeld-out Test Month: {test_month} (Actual Total: ₹{actual_total:,.2f})")
    print(f"Mean Absolute Error (MAE): ₹{mae:,.2f} ({mae / actual_total:.1%} of monthly total)")

    print("\n--- Test Month Predictions at Different Days ---")
    for day in [5, 10, 15, 20, 25]:
        row = test_df[test_df["day_of_month"] == day]
        if not row.empty:
            pred_val = model.predict(row[FEATURE_COLS])[0]
            spent_so_far = row["cumulative_spend"].iloc[0]
            print(
                f"  Day {day:2d}: Spent ₹{spent_so_far:>10,.2f}  -->  "
                f"Predicted Month-End: ₹{pred_val:,.2f}"
            )

    # Retrain on ALL complete months before saving for production use
    model.fit(snapshots[FEATURE_COLS], snapshots["month_total"])
    joblib.dump(model, model_path)
    print(f"\nSaved trained Forecaster model to: {model_path}")

    if not latest_partial.empty:
        live_pred = model.predict(latest_partial[FEATURE_COLS])[0]
        ym = latest_partial["year_month"].iloc[0]
        day = latest_partial["day_of_month"].iloc[0]
        spent = latest_partial["cumulative_spend"].iloc[0]
        print(
            f"\n--- Live Forecast for Current Month ({ym}, up to Day {day}) ---\n"
            f"  Spent so far: ₹{spent:,.2f}  -->  Projected Month-End: ₹{live_pred:,.2f}"
        )


if __name__ == "__main__":
    main()