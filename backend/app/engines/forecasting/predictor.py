"""Simple trend-based demand forecasting (no ML dependency required)."""
from dataclasses import dataclass
from datetime import date, timedelta
from typing import List, Optional
import statistics


@dataclass
class ForecastPoint:
    forecast_date: date
    predicted: float
    lower_bound: float
    upper_bound: float


def forecast_demand(
    historical_values: List[float],  # daily demand values, oldest-first
    historical_dates: List[date],
    horizon_days: int = 30,
    base_date: Optional[date] = None,
) -> List[ForecastPoint]:
    """
    Simple moving-average forecast with ±15% confidence interval.
    Uses last 7-day and last 30-day averages with trend adjustment.
    """
    if not historical_values or len(historical_values) < 3:
        # Fallback: flat forecast from last known value or 0
        last = historical_values[-1] if historical_values else 0.0
        start = base_date or date.today()
        return [
            ForecastPoint(
                forecast_date=start + timedelta(days=i + 1),
                predicted=round(last, 2),
                lower_bound=round(last * 0.85, 2),
                upper_bound=round(last * 1.15, 2),
            )
            for i in range(horizon_days)
        ]

    window_7 = historical_values[-7:]
    window_30 = historical_values[-30:] if len(historical_values) >= 30 else historical_values

    avg_7 = statistics.mean(window_7)
    avg_30 = statistics.mean(window_30)

    # Simple trend: if recent avg > long avg, demand is rising
    trend_factor = avg_7 / avg_30 if avg_30 > 0 else 1.0
    trend_factor = max(0.7, min(trend_factor, 1.5))  # cap extreme trends

    std = statistics.stdev(historical_values) if len(historical_values) > 1 else avg_7 * 0.1

    start = base_date or (historical_dates[-1] if historical_dates else date.today())
    points: List[ForecastPoint] = []

    for i in range(horizon_days):
        # Trend dampens toward 1.0 over horizon (reversion to mean)
        damping = 1.0 - (i / horizon_days) * (1.0 - (1.0 + trend_factor) / 2.0)
        predicted = avg_30 * (trend_factor ** 0.3) * damping
        predicted = max(0.0, predicted)

        ci = std * 1.645  # ~90% CI
        points.append(ForecastPoint(
            forecast_date=start + timedelta(days=i + 1),
            predicted=round(predicted, 2),
            lower_bound=round(max(0.0, predicted - ci), 2),
            upper_bound=round(predicted + ci, 2),
        ))

    return points


def calculate_model_accuracy(actuals: List[float], predictions: List[float]) -> dict:
    """MAPE and RMSE for forecast evaluation."""
    if not actuals or not predictions or len(actuals) != len(predictions):
        return {"mape": None, "rmse": None}

    n = len(actuals)
    mape = sum(
        abs(a - p) / max(a, 1) for a, p in zip(actuals, predictions)
    ) / n * 100
    rmse = (sum((a - p) ** 2 for a, p in zip(actuals, predictions)) / n) ** 0.5

    return {"mape": round(mape, 2), "rmse": round(rmse, 2)}
