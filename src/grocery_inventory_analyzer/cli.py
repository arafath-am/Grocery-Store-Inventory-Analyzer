import argparse
from pathlib import Path

from .data_loader import load_inventory, load_sales, load_suppliers
from .reports import build_all_reports


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze grocery inventory, sales, expiry risk, and reorder needs."
    )
    parser.add_argument("--inventory", required=True, help="Path to inventory CSV file")
    parser.add_argument("--sales", required=True, help="Path to sales CSV file")
    parser.add_argument("--suppliers", required=True, help="Path to suppliers CSV file")
    parser.add_argument("--out", default="outputs", help="Output folder for generated reports")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    inventory = load_inventory(args.inventory)
    sales = load_sales(args.sales)
    suppliers = load_suppliers(args.suppliers)

    saved_files = build_all_reports(inventory, sales, suppliers, Path(args.out))

    print("
Grocery Inventory Analyzer finished successfully.")
    print("Generated files:")
    for name, path in saved_files.items():
        print(f"- {name}: {path}")


if __name__ == "__main__":
    main()
