from pathlib import Path
import pandas as pd


REQUIRED_INVENTORY_COLUMNS = {
    "product_id",
    "product_name",
    "category",
    "current_stock",
    "reorder_level",
    "unit_cost",
    "unit_price",
    "expiry_date",
    "supplier_id",
}

REQUIRED_SALES_COLUMNS = {
    "sale_date",
    "product_id",
    "quantity_sold",
    "unit_price",
}

REQUIRED_SUPPLIER_COLUMNS = {
    "supplier_id",
    "supplier_name",
    "lead_time_days",
}


def _read_csv(path: str | Path) -> pd.DataFrame:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    return pd.read_csv(file_path)


def _validate_columns(df: pd.DataFrame, required_columns: set[str], file_label: str) -> None:
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"{file_label} is missing required columns: {sorted(missing)}")


def load_inventory(path: str | Path) -> pd.DataFrame:
    df = _read_csv(path)
    _validate_columns(df, REQUIRED_INVENTORY_COLUMNS, "Inventory file")
    df = df.copy()
    df["expiry_date"] = pd.to_datetime(df["expiry_date"], errors="coerce")
    numeric_cols = ["current_stock", "reorder_level", "unit_cost", "unit_price"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    return df


def load_sales(path: str | Path) -> pd.DataFrame:
    df = _read_csv(path)
    _validate_columns(df, REQUIRED_SALES_COLUMNS, "Sales file")
    df = df.copy()
    df["sale_date"] = pd.to_datetime(df["sale_date"], errors="coerce")
    df["quantity_sold"] = pd.to_numeric(df["quantity_sold"], errors="coerce").fillna(0)
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0)
    df["sales_amount"] = df["quantity_sold"] * df["unit_price"]
    return df


def load_suppliers(path: str | Path) -> pd.DataFrame:
    df = _read_csv(path)
    _validate_columns(df, REQUIRED_SUPPLIER_COLUMNS, "Supplier file")
    df = df.copy()
    df["lead_time_days"] = pd.to_numeric(df["lead_time_days"], errors="coerce").fillna(0)
    return df
