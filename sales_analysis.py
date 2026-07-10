import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_FILE = Path("supermarket_sales.csv")
OUTPUT_DIR = Path("output")
CHARTS_DIR = OUTPUT_DIR / "charts"
OUTPUT_DIR.mkdir(exist_ok=True)
CHARTS_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_FILE)
df.columns = [c.strip() for c in df.columns]

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Time"] = pd.to_datetime(df["Time"], format="%H:%M", errors="coerce")
df["Month"] = df["Date"].dt.to_period("M").astype(str)
df["Hour"] = df["Time"].dt.hour

print("Shape:", df.shape)
print("\nMissing values:\n", df.isna().sum())
print("\nDuplicate rows:", df.duplicated().sum())

top_products = (
    df.groupby("Product line")["Quantity"]
      .sum()
      .sort_values(ascending=False)
)

monthly_sales = (
    df.groupby("Month")["Total"]
      .sum()
      .sort_index()
)

profit_by_category = (
    df.groupby("Product line")["gross income"]
      .sum()
      .sort_values(ascending=False)
)

city_performance = (
    df.groupby("City")
      .agg(
          Sales=("Total", "sum"),
          Profit=("gross income", "sum"),
          Transactions=("Invoice ID", "count"),
          Quantity=("Quantity", "sum"),
      )
      .sort_values("Sales", ascending=False)
)

peak_hours = (
    df.groupby("Hour")
      .agg(
          Sales=("Total", "sum"),
          Transactions=("Invoice ID", "count"),
          Quantity=("Quantity", "sum"),
      )
      .sort_index()
)

print("\nBest-selling categories by quantity:\n", top_products)
print("\nMonthly sales:\n", monthly_sales)
print("\nProfit by category:\n", profit_by_category)
print("\nCity performance:\n", city_performance)
print("\nPeak sales hours:\n", peak_hours.sort_values("Sales", ascending=False).head())

top_products.sort_values().plot(kind="barh", figsize=(10, 6), title="Best-Selling Product Categories")
plt.xlabel("Quantity Sold")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "top_products.png", dpi=180)
plt.close()

monthly_sales.plot(kind="line", marker="o", figsize=(9, 5), title="Monthly Sales")
plt.xlabel("Month")
plt.ylabel("Total Sales")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "monthly_sales.png", dpi=180)
plt.close()

profit_by_category.sort_values().plot(kind="barh", figsize=(10, 6), title="Profit by Category")
plt.xlabel("Gross Income")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "profit_by_category.png", dpi=180)
plt.close()

city_performance["Sales"].plot(kind="bar", figsize=(8, 5), title="Sales by City")
plt.xlabel("City")
plt.ylabel("Total Sales")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "city_sales.png", dpi=180)
plt.close()

peak_hours["Sales"].plot(kind="line", marker="o", figsize=(10, 5), title="Sales by Hour")
plt.xlabel("Hour")
plt.ylabel("Total Sales")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "peak_hours.png", dpi=180)
plt.close()

with pd.ExcelWriter(OUTPUT_DIR / "analysis_results.xlsx") as writer:
    top_products.rename("Quantity").to_excel(writer, sheet_name="Top Products")
    monthly_sales.rename("Sales").to_excel(writer, sheet_name="Monthly Sales")
    profit_by_category.rename("Profit").to_excel(writer, sheet_name="Category Profit")
    city_performance.to_excel(writer, sheet_name="City Performance")
    peak_hours.to_excel(writer, sheet_name="Peak Hours")

print("\nAnalysis completed. Results saved in the output folder.")
