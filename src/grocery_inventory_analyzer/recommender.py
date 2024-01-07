import numpy as np
import pandas as pd
from .analyzer import product_sales_velocity


def reorder_recommendations(
    inventory: pd.DataFrame,
    sales: pd.DataFrame,
    suppliers: pd.DataFrame,
    safety_stock_days: int = 5,
    velocity_window_days: int = 14,
) -> pd.DataFrame:
    """Recommend reorder quantities using sales velocity and supplier lead time."""
    velocity = product_sales_velocity(sales, inventory, window_days=velocity_window_days)

    base = inventory.merge(
        suppliers[["supplier_id", "supplier_name", "lead_time_days"]],
        on="supplier_id",
        how="left",
    ).merge(
        velocity[["product_id", "avg_daily_sales", "estimated_days_of_stock_left"]],
        on="product_id",
        how="left",
    )

    base["avg_daily_sales"] = base["avg_daily_sales"].fillna(0)
    base["lead_time_days"] = base["lead_time_days"].fillna(0)

    base["lead_time_demand"] = base["avg_daily_sales"] * base["lead_time_days"]
    base["safety_stock"] = base["avg_daily_sales"] * safety_stock_days
    base["projected_need"] = base["lead_time_demand"] + base["safety_stock"]

    base["recommended_order_qty"] = np.maximum(
        np.ceil(base["projected_need"] - base["current_stock"]),
        0,
    ).astype(int)

    base["stock_status"] = np.select(
        [
            base["current_stock"] < base["reorder_level"],
            base["estimated_days_of_stock_left"] <= base["lead_time_days"] + safety_stock_days,
        ],
        ["Below Reorder Level", "May Stock Out Soon"],
        default="Healthy",
    )

    result = base[
        (base["recommended_order_qty"] > 0)
        | (base["current_stock"] < base["reorder_level"])
        | (base["stock_status"] == "May Stock Out Soon")
    ].copy()

    columns = [
        "product_id",
        "product_name",
        "category",
        "supplier_name",
        "current_stock",
        "reorder_level",
        "avg_daily_sales",
        "lead_time_days",
        "estimated_days_of_stock_left",
        "stock_status",
        "recommended_order_qty",
    ]

    result["avg_daily_sales"] = result["avg_daily_sales"].round(2)
    result["estimated_days_of_stock_left"] = result["estimated_days_of_stock_left"].round(1)

    return result.sort_values(
        ["stock_status", "recommended_order_qty"], ascending=[True, False]
    )[columns]
