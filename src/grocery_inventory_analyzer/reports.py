from pathlib import Path
import pandas as pd

from .analyzer import (
    inventory_summary,
    low_stock_items,
    expiry_risk,
    category_performance,
    fast_moving_items,
    slow_moving_items,
)
from .recommender import reorder_recommendations
from .visuals import create_charts


def save_report(df: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


def build_all_reports(
    inventory: pd.DataFrame,
    sales: pd.DataFrame,
    suppliers: pd.DataFrame,
    output_dir: str | Path,
) -> dict[str, Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    reports = {
        "inventory_summary": inventory_summary(inventory),
        "low_stock_items": low_stock_items(inventory),
        "expiry_risk": expiry_risk(inventory),
        "category_performance": category_performance(inventory, sales),
        "reorder_recommendations": reorder_recommendations(inventory, sales, suppliers),
        "fast_moving_items": fast_moving_items(sales, inventory),
        "slow_moving_items": slow_moving_items(sales, inventory),
    }

    saved_files: dict[str, Path] = {}
    for report_name, report_df in reports.items():
        file_path = out / f"{report_name}.csv"
        save_report(report_df, file_path)
        saved_files[report_name] = file_path

    chart_files = create_charts(inventory, sales, reports["expiry_risk"], out)
    saved_files.update(chart_files)
    return saved_files
