#!/usr/bin/env python3
"""
Export product_research-style JSON array to Excel for Product Daily Report.
Usage:
  python export_excel.py --input products.json --output ProductDaily.xlsx
  or  cat products.json | python export_excel.py -o ProductDaily.xlsx
"""
import argparse
import json
import sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", "-i", help="Input JSON file (array of product objects)")
    ap.add_argument("--output", "-o", default="ProductDaily.xlsx", help="Output xlsx path")
    args = ap.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = json.load(sys.stdin)

    if not isinstance(data, list):
        data = data.get("items", data.get("data", [data]))

    try:
        import openpyxl
        from openpyxl.styles import Font, Alignment
    except ImportError:
        sys.stderr.write("pip install openpyxl\n")
        sys.exit(1)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "ProductDaily"

    columns = [
        "ASIN", "Title", "Price(€)", "Monthly units", "Variations", "Rating", "Review count",
        "Launch date", "Seller country", "Product URL"
    ]
    col_map = {
        "ASIN": ["asin"],
        "Title": ["title", "name"],
        "Price(€)": ["price"],
        "Monthly units": ["total_units", "units", "sales"],
        "Variations": ["variations", "variationCount"],
        "Rating": ["rating"],
        "Review count": ["reviews", "ratings", "reviewCount"],
        "Launch date": ["available_date", "availableDate", "available_month"],
        "Seller country": ["seller_nation", "sellerNation", "seller_country"],
    }

    def get_cell(obj, keys, default=""):
        for k in keys:
            if isinstance(obj, dict) and k in obj:
                v = obj[k]
                return v if v is not None else default
        return default

    for c, name in enumerate(columns, 1):
        ws.cell(row=1, column=c, value=name)
        ws.cell(row=1, column=c).font = Font(bold=True)

    for row_idx, item in enumerate(data[:100], start=2):
        asin = get_cell(item, ["asin"])
        ws.cell(row=row_idx, column=1, value=asin)
        ws.cell(row=row_idx, column=2, value=get_cell(item, ["title", "name"]))
        ws.cell(row=row_idx, column=3, value=get_cell(item, ["price"]))
        ws.cell(row=row_idx, column=4, value=get_cell(item, ["total_units", "units", "sales"]))
        ws.cell(row=row_idx, column=5, value=get_cell(item, ["variations", "variationCount"]))
        ws.cell(row=row_idx, column=6, value=get_cell(item, ["rating"]))
        ws.cell(row=row_idx, column=7, value=get_cell(item, ["reviews", "ratings", "reviewCount"]))
        ws.cell(row=row_idx, column=8, value=get_cell(item, ["available_date", "availableDate", "available_month"]))
        ws.cell(row=row_idx, column=9, value=get_cell(item, ["seller_nation", "sellerNation", "seller_country"]))
        ws.cell(row=row_idx, column=10, value=f"https://www.amazon.de/dp/{asin}" if asin else "")

    wb.save(args.output)
    print(args.output)

if __name__ == "__main__":
    main()
