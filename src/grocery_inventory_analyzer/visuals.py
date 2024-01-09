from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def _save_bar_chart(data: pd.Series, title: str, ylabel: str, output_path: Path) -> None:
    plt.figure(figsize=(10, 6))
    data.plot(kind="bar")
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xlabel("")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


def create_charts(
    inventory: pd.DataFrame,
    sales: pd.DataFrame,
    expiry_report: pd.DataFrame,
    output_dir: Path,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: dict[str, Path] = {}

    inventory_value = inventory.assign(
        inventory_value=inventory["current_stock"] * inventory["unit_cost"]
    ).groupby("category")["inventory_value"].sum().sort_values(ascending=False)

    path = output_dir / "inventory_value_by_category.png"
    _save_bar_chart(inventory_value, "Inventory Value by Category", "Inventory Value", path)
    saved["inventory_value_by_category_chart"] = path

    sales_with_category = sales.merge(
        inventory[["product_id", "category"]], on="product_id", how="left"
    )
    sales_by_category = sales_with_category.groupby("category")["sales_amount"].sum().sort_values(ascending=False)

    path = output_dir / "sales_by_category.png"
    _save_bar_chart(sales_by_category, "Sales Revenue by Category", "Sales Revenue", path)
    saved["sales_by_category_chart"] = path

    if not expiry_report.empty:
        expiry_counts = expiry_report.groupby("category")["product_id"].count().sort_values(ascending=False)
    else:
        expiry_counts = pd.Series(dtype="int64")

    path = output_dir / "expiry_risk_by_category.png"
    if not expiry_counts.empty:
        _save_bar_chart(expiry_counts, "Expiry Risk Items by Category", "Product Count", path)
    else:
        plt.figure(figsize=(8, 5))
        plt.title("Expiry Risk Items by Category")
        plt.text(0.5, 0.5, "No expiry risk items found", ha="center", va="center")
        plt.axis("off")
        plt.savefig(path)
        plt.close()
    saved["expiry_risk_by_category_chart"] = path

    return saved
