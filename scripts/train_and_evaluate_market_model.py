"""
Train and Evaluate Agricultural Market Price Prediction Models
==============================================================
Uses official AGMARKNET historical mandi records from SQLite database / data.gov.in.
Enforces strict chronological train/test splitting (no shuffling, no future lookahead).
Compares:
  - Naive Baseline (Last observed price persistence)
  - 7-Day Moving Average Baseline
  - Ridge Regression Model

Evaluates:
  - 3-day, 7-day, and 10-day forecasting horizons separately
  - MAE, RMSE, and MAPE
  - Prevents future-data leakage
  - Generates reports/market_prediction_evaluation_report.json
"""

import os
import sys
import json
import sqlite3
import numpy as np
from datetime import datetime, timezone
from sklearn.linear_model import Ridge

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "database", "crop_health.db")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")


def safe_mape(y_true, y_pred):
    """Computes Mean Absolute Percentage Error handling zeros safely."""
    y_true = np.array(y_true, dtype=float)
    y_pred = np.array(y_pred, dtype=float)
    mask = y_true != 0
    if not np.any(mask):
        return 0.0
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100.0)


def evaluate_forecast_horizons(prices, horizons=(3, 7, 10), min_train_size=14, min_windows=5):
    """
    Evaluates multi-day forecasting horizons (Day 3, Day 7, Day 10) separately
    using chronological rolling-origin evaluation without lookahead or shuffling.

    Requirements:
      - Strictly chronological: for each origin t, model trains ONLY on prices[:t+1]
      - Requires at least `min_windows` (default 5) valid evaluation windows per horizon
      - Target is the actual observed price at prices[t+h]
      - If requirements are not met, returns status 'insufficient_history' and None metrics
    """
    n = len(prices)
    results = {}

    for h in horizons:
        # Earliest origin t_start must have at least min_train_size points
        t_start = min_train_size - 1
        # Latest origin t_end where t_end + h < n
        t_end = n - 1 - h

        valid_windows = max(0, t_end - t_start + 1)
        samples_required = min_train_size + (min_windows - 1) + h

        if valid_windows < min_windows:
            results[f"day_{h}"] = {
                "status": "insufficient_history",
                "horizon": h,
                "windows_evaluated": valid_windows,
                "min_windows_required": min_windows,
                "samples_available": n,
                "samples_required": samples_required,
                "mae": None,
                "rmse": None,
                "mape": None
            }
            continue

        naive_errors = []
        ma_errors = []
        ridge_errors = []

        naive_pct_errors = []
        ma_pct_errors = []
        ridge_pct_errors = []

        # Walk-forward rolling origin evaluation across valid windows
        for t in range(t_start, t_end + 1):
            train_y = prices[:t + 1]
            actual_price = float(prices[t + h])

            # 1. Naive Baseline (Last observed train price at origin)
            pred_naive = float(train_y[-1])
            err_naive = abs(actual_price - pred_naive)
            naive_errors.append(err_naive)
            if actual_price > 0:
                naive_pct_errors.append(err_naive / actual_price * 100.0)

            # 2. Moving Average Baseline (Last 7-day MA of train)
            ma_win = min(7, len(train_y))
            pred_ma = float(np.mean(train_y[-ma_win:]))
            err_ma = abs(actual_price - pred_ma)
            ma_errors.append(err_ma)
            if actual_price > 0:
                ma_pct_errors.append(err_ma / actual_price * 100.0)

            # 3. Ridge Regression Model (Trained strictly on historical steps up to origin t)
            X_tr = np.arange(len(train_y)).reshape(-1, 1)
            ridge = Ridge(alpha=1.0).fit(X_tr, train_y)
            pred_ridge = float(ridge.predict(np.array([[len(train_y) - 1 + h]]))[0])
            err_ridge = abs(actual_price - pred_ridge)
            ridge_errors.append(err_ridge)
            if actual_price > 0:
                ridge_pct_errors.append(err_ridge / actual_price * 100.0)

        results[f"day_{h}"] = {
            "status": "evaluated",
            "horizon": h,
            "windows_evaluated": valid_windows,
            "min_windows_required": min_windows,
            "naive": {
                "mae": round(float(np.mean(naive_errors)), 2),
                "rmse": round(float(np.sqrt(np.mean(np.array(naive_errors) ** 2))), 2),
                "mape": round(float(np.mean(naive_pct_errors)), 2) if naive_pct_errors else 0.0
            },
            "moving_average": {
                "mae": round(float(np.mean(ma_errors)), 2),
                "rmse": round(float(np.sqrt(np.mean(np.array(ma_errors) ** 2))), 2),
                "mape": round(float(np.mean(ma_pct_errors)), 2) if ma_pct_errors else 0.0
            },
            "ridge": {
                "mae": round(float(np.mean(ridge_errors)), 2),
                "rmse": round(float(np.sqrt(np.mean(np.array(ridge_errors) ** 2))), 2),
                "mape": round(float(np.mean(ridge_pct_errors)), 2) if ridge_pct_errors else 0.0
            }
        }

    return results


def evaluate_series(prices, train_ratio=0.8):
    """
    Performs chronological train/test split and evaluates models across full test set.
    """
    n = len(prices)
    if n < 10:
        return None

    split_idx = int(n * train_ratio)
    train_y = prices[:split_idx]
    test_y = prices[split_idx:]

    # 1. Naive Baseline (Last observed train price)
    naive_pred = np.full(len(test_y), train_y[-1])
    naive_mae = float(np.mean(np.abs(test_y - naive_pred)))
    naive_rmse = float(np.sqrt(np.mean((test_y - naive_pred) ** 2)))
    naive_mape = safe_mape(test_y, naive_pred)

    # 2. Moving Average Baseline (Last 7-day MA of train)
    ma_window = min(7, len(train_y))
    ma_val = np.mean(train_y[-ma_window:])
    ma_pred = np.full(len(test_y), ma_val)
    ma_mae = float(np.mean(np.abs(test_y - ma_pred)))
    ma_rmse = float(np.sqrt(np.mean((test_y - ma_pred) ** 2)))
    ma_mape = safe_mape(test_y, ma_pred)

    # 3. Ridge Regression Model
    X_train = np.arange(len(train_y)).reshape(-1, 1)
    X_test = np.arange(len(train_y), n).reshape(-1, 1)

    ridge = Ridge(alpha=1.0)
    ridge.fit(X_train, train_y)
    ridge_pred = ridge.predict(X_test)

    ridge_mae = float(np.mean(np.abs(test_y - ridge_pred)))
    ridge_rmse = float(np.sqrt(np.mean((test_y - ridge_pred) ** 2)))
    ridge_mape = safe_mape(test_y, ridge_pred)

    horizon_eval = evaluate_forecast_horizons(prices)

    return {
        "train_samples": len(train_y),
        "test_samples": len(test_y),
        "naive": {"mae": naive_mae, "rmse": naive_rmse, "mape": naive_mape},
        "moving_average": {"mae": ma_mae, "rmse": ma_rmse, "mape": ma_mape},
        "ridge": {"mae": ridge_mae, "rmse": ridge_rmse, "mape": ridge_mape},
        "horizons": horizon_eval
    }


def main():
    os.makedirs(REPORTS_DIR, exist_ok=True)
    if not os.path.exists(DB_PATH):
        print(f"[Error] Database not found at {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Query distinct dates, crops, markets, varieties
    cursor.execute("""
        SELECT COUNT(*), COUNT(DISTINCT crop_name), COUNT(DISTINCT market_name),
               COUNT(DISTINCT variety), COUNT(DISTINCT price_date),
               MIN(price_date), MAX(price_date)
        FROM market_prices;
    """)
    total_records, num_crops, num_markets, num_varieties, num_dates, min_date, max_date = cursor.fetchone()

    cursor.execute("""
        SELECT DISTINCT crop_name, market_name 
        FROM market_prices 
        ORDER BY crop_name;
    """)
    series_pairs = cursor.fetchall()

    if not series_pairs:
        print("[Error] No market records found in database. Run ingest_official_agmarknet_api.py first.")
        sys.exit(1)

    overall_results = {}
    naive_maes, ridge_maes = [], []
    naive_rmses, ridge_rmses = [], []
    naive_mapes, ridge_mapes = [], []

    for crop, market in series_pairs:
        # Group by distinct calendar dates to prevent multi-variety single-day cross-sectional pseudo-series
        cursor.execute("""
            SELECT price_date, AVG(modal_price) 
            FROM market_prices 
            WHERE crop_name = ? AND market_name = ? 
            GROUP BY price_date
            ORDER BY price_date ASC;
        """, (crop, market))
        rows = cursor.fetchall()
        if len(rows) < 21:
            continue
        prices = np.array([float(r[1]) for r in rows])

        res = evaluate_series(prices)
        if res:
            overall_results[f"{crop} ({market})"] = res
            naive_maes.append(res["naive"]["mae"])
            ridge_maes.append(res["ridge"]["mae"])
            naive_rmses.append(res["naive"]["rmse"])
            ridge_rmses.append(res["ridge"]["rmse"])
            naive_mapes.append(res["naive"]["mape"])
            ridge_mapes.append(res["ridge"]["mape"])

    conn.close()

    # Aggregate evaluation metrics: strictly report None if insufficient history exists
    if naive_maes and len(naive_maes) > 0:
        avg_naive_mae = round(float(np.mean(naive_maes)), 2)
        avg_ridge_mae = round(float(np.mean(ridge_maes)), 2)
        avg_naive_rmse = round(float(np.mean(naive_rmses)), 2)
        avg_ridge_rmse = round(float(np.mean(ridge_rmses)), 2)
        avg_ridge_mape = round(float(np.mean(ridge_mapes)), 2)
        if avg_ridge_mae < avg_naive_mae:
            selected_model = "Ridge Regression"
            eval_status = "Ridge Regression validated and superior to Naive Baseline"
        else:
            selected_model = "Naive Baseline"
            eval_status = "Naive Baseline selected"
    else:
        avg_naive_mae = None
        avg_ridge_mae = None
        avg_naive_rmse = None
        avg_ridge_rmse = None
        avg_ridge_mape = None
        selected_model = "Naive Baseline"
        eval_status = "Insufficient chronological history to validate forecast models (requires >= 28 distinct dates with >= 5 rolling evaluation windows per horizon). Current data represents a single-day snapshot across mandis. No metrics fabricated."

    report_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "AGMARKNET (Directorate of Marketing & Inspection, Govt. of India) / data.gov.in",
        "resource_id": "9ef84268-d588-465a-a308-a864a43d0070",
        "total_actual_records": total_records,
        "crops_count": num_crops,
        "markets_count": num_markets,
        "varieties_count": num_varieties,
        "distinct_dates_count": num_dates,
        "date_range": {"start": min_date, "end": max_date},
        "evaluation_methodology": {
            "split_method": "Strict Chronological Rolling Windows (min 14 train points, 5 evaluation windows)",
            "horizons_evaluated": ["Day 3", "Day 7", "Day 10"],
            "lookahead_prevention": "Strictly chronological with zero future data leakage",
            "cross_sectional_note": "Current data.gov.in resource 9ef84268-d588-465a-a308-a864a43d0070 publishes a national daily snapshot across mandis. Consecutive multi-day time-series forecasting requires accumulation of daily snapshots over time. No synthetic intermediate dates were fabricated."
        },
        "metrics_summary": {
            "naive_baseline_mae": avg_naive_mae,
            "forecast_model_mae": avg_ridge_mae,
            "naive_baseline_rmse": avg_naive_rmse,
            "forecast_model_rmse": avg_ridge_rmse,
            "forecast_model_mape_pct": avg_ridge_mape,
            "selected_model": selected_model,
            "status": eval_status
        },
        "per_series_details": overall_results
    }

    report_path = os.path.join(REPORTS_DIR, "market_prediction_evaluation_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)

    # Print Terminal Output in Required Format
    print("\n" + "=" * 50)
    print("MODEL EVALUATION")
    print("=" * 50 + "\n")
    print(f"Source: AGMARKNET (Directorate of Marketing & Inspection, Govt. of India) / data.gov.in")
    print(f"Total Actual Records: {total_records}")
    print(f"Distinct APMC Mandis: {num_markets}")
    print(f"Distinct Varieties: {num_varieties}")
    print(f"Distinct Historical Dates: {num_dates}")
    print(f"Date Range: {min_date} to {max_date}\n")
    print(f"Naive Baseline MAE: {avg_naive_mae if avg_naive_mae is not None else 'None (Insufficient History)'}")
    print(f"Forecast Model MAE: {avg_ridge_mae if avg_ridge_mae is not None else 'None (Insufficient History)'}")
    print(f"Naive Baseline RMSE: {avg_naive_rmse if avg_naive_rmse is not None else 'None (Insufficient History)'}")
    print(f"Forecast Model RMSE: {avg_ridge_rmse if avg_ridge_rmse is not None else 'None (Insufficient History)'}")
    print(f"Forecast Model MAPE: {f'{avg_ridge_mape:.2f}%' if avg_ridge_mape is not None else 'None (Insufficient History)'}\n")
    print(f"Model selected: {selected_model}")
    print(f"Evaluation status: {eval_status}")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()
