# Product Daily Report (OpenClaw skill)

OpenClaw skill for Amazon DE Furniture product scouting: filter by price, monthly units, variations, rating, launch date, and seller location (China/Hong Kong), collect the top 100 products, and deliver a table to Feishu (and optionally an Excel backup).

## Requirements

- **SellerSprite MCP** configured (e.g. in OpenClaw `workspace/config/mcporter.json`) with `product_node` and `product_research` tools.
- **Feishu** channel enabled in OpenClaw with `feishu_doc` tool available.
- **OpenClaw** workspace: install by copying this folder to `~/.openclaw/workspace/skills/product-daily-report/` (or symlink).

## Default filters

| Dimension      | Value |
|----------------|-------|
| Marketplace    | Amazon DE |
| Category       | Furniture |
| Price          | 8–15 EUR |
| Monthly units  | 50–500 |
| Variations     | ≤ 8 |
| Rating         | ≥ 3.5 |
| Launch date    | From 2022-01-01 |
| Seller location| China / Hong Kong |

## Optional: Excel export

```bash
pip install openpyxl
python scripts/export_excel.py -i products.json -o ProductDaily.xlsx
```

## License

MIT
