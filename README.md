# Grocery Store Inventory Analyzer

This is a medium-sized Python data analysis project that studies grocery store inventory and sales data using **Pandas** and **NumPy**. The idea is simple: a grocery store has products sitting on shelves, products selling every day, some items getting close to expiry, and some items running out faster than the owner expects. This project reads those files and turns them into useful reports.

I wanted this project to feel like a real student portfolio project, not some fake “AI-powered enterprise platform” with three lines of code hiding behind a dramatic README. It is practical, small enough to understand, and still has enough logic to talk about in an interview without sounding like I downloaded a random notebook at 2 AM and prayed.

## What the project does

The analyzer takes three CSV files:

- `inventory.csv` - current product stock and product details
- `sales.csv` - historical daily sales
- `suppliers.csv` - supplier names and lead times

Then it generates reports like:

- Inventory health summary
- Low stock items
- Expiry risk items
- Category-wise performance
- Reorder recommendations
- Slow moving items
- Fast moving items
- Simple demand forecast using rolling averages
- Basic charts for inventory value, category sales, and expiry risk

The project is mainly built around **Pandas groupby, merge, filtering, aggregation, rolling averages, NumPy calculations, and clean data analysis workflow**. You know, the actual stuff used in data jobs before everyone started calling every CSV file a “lakehouse asset.”

## Project structure

```text
grocery-inventory-analyzer/
│
├── data/
│   ├── sample_inventory.csv
│   ├── sample_sales.csv
│   └── sample_suppliers.csv
│
├── outputs/
│   └── .gitkeep
│
├── scripts/
│   └── generate_sample_data.py
│
├── src/
│   └── grocery_inventory_analyzer/
│       ├── __init__.py
│       ├── analyzer.py
│       ├── cli.py
│       ├── data_loader.py
│       ├── recommender.py
│       ├── reports.py
│       └── visuals.py
│
├── tests/
│   └── test_analyzer.py
│
├── .github/workflows/python-ci.yml
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Main idea

A grocery store has to make small decisions every day:

- Which items should be reordered?
- Which items are sitting too long?
- Which products are selling fast?
- Which category brings more revenue?
- Which products may expire soon?
- How much inventory value is currently stuck on shelves?

This project answers those questions from raw data.

It is not trying to be Walmart's supply chain brain, relax. It is a clean data analytics project that shows how Python can help with real business decisions.

## Tech stack

- Python 3.10+
- Pandas
- NumPy
- Matplotlib
- Pytest

## How to run the project

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/grocery-inventory-analyzer.git
cd grocery-inventory-analyzer
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the analyzer

```bash
python -m grocery_inventory_analyzer.cli \
  --inventory data/sample_inventory.csv \
  --sales data/sample_sales.csv \
  --suppliers data/sample_suppliers.csv \
  --out outputs
```

On Windows PowerShell, use this instead:

```powershell
python -m grocery_inventory_analyzer.cli `
  --inventory data/sample_inventory.csv `
  --sales data/sample_sales.csv `
  --suppliers data/sample_suppliers.csv `
  --out outputs
```

After running, check the `outputs/` folder.

## Output files

The app creates these reports:

```text
outputs/
├── category_performance.csv
├── expiry_risk.csv
├── fast_moving_items.csv
├── inventory_summary.csv
├── low_stock_items.csv
├── reorder_recommendations.csv
├── slow_moving_items.csv
├── inventory_value_by_category.png
├── sales_by_category.png
└── expiry_risk_by_category.png
```

## Example reports

### Low stock report

This report finds products where current stock is below the reorder level.

Example columns:

```text
product_id, product_name, category, current_stock, reorder_level, stock_gap
```

### Reorder recommendation report

This is the most useful part of the project. It combines inventory, sales, and supplier lead time to estimate whether a product needs to be reordered.

It considers:

- average daily demand
- supplier lead time
- safety stock
- current stock
- reorder level
- recommended order quantity

The formula is intentionally simple so the logic is easy to explain:

```text
recommended_order_qty = max(projected_need + safety_stock - current_stock, 0)
```

This is not some magical optimization algorithm. It is understandable, explainable, and good enough for a student-level analytics project. A rare moment where software acts normal.

### Expiry risk report

This report flags products that are close to expiry. For grocery stores, this is important because expired products are waste, and waste is basically money doing a disappearing act.

Items are marked as:

- Critical: expires in 7 days or less
- Warning: expires in 8 to 30 days
- Safe: more than 30 days

### Category performance report

This report shows which categories are performing better based on:

- total quantity sold
- total revenue
- average units sold per product
- inventory value

## Generate fresh sample data

The repo already includes sample data, so you do not need this step. But if you want a fresh dataset:

```bash
python scripts/generate_sample_data.py
```

This will overwrite the files inside `data/`.

## Run tests

```bash
pytest
```

The tests check core logic like low-stock detection, expiry risk calculation, and reorder quantity generation.

## Why this project is good for GitHub

This project is simple enough that someone can actually understand it, but it is not too tiny. It shows:

- Data cleaning
- Pandas joins
- Aggregations
- Rolling averages
- Basic forecasting logic
- Business rule implementation
- Report generation
- CLI usage
- Testing
- Clean folder structure

For a CS grad portfolio, this is honestly a nice project because it connects programming with business thinking. It is not just “I trained a model.” It shows you can take messy-ish operational data and produce useful outputs. Employers like that because, tragically, companies still run on spreadsheets and chaos.

## Possible future improvements

Some useful next steps:

- Add Streamlit dashboard
- Store reports in SQLite
- Add barcode/product search
- Add ABC inventory analysis
- Add anomaly detection for sudden sales spikes
- Add email alerts for low stock
- Add forecast using Prophet or scikit-learn
- Deploy dashboard on Render or Streamlit Cloud

## Interview explanation

You can explain the project like this:

> I built a grocery inventory analyzer using Pandas and NumPy. It reads inventory, sales, and supplier data, cleans and joins them, then generates business reports like low-stock items, expiry risk, category performance, and reorder recommendations. I used rolling averages to estimate product demand and combined that with supplier lead time and safety stock to recommend reorder quantities. I also added charts, tests, and a CLI so the project can run like a small real-world data tool instead of just a notebook.

That is a clean answer. Not too dramatic. Not too tiny. Just useful.
