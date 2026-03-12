---
name: product-daily-report
description: |
  Amazon product daily report for DE Furniture. Uses SellerSprite MCP tools product_research / product_node to filter products by marketplace and category (price, monthly units, variation count, rating, launch date, seller location), collect the top 100 products, build a table, and send it to Feishu as a cloud doc (and optionally as an Excel backup). Trigger when the user asks for a daily product scouting report for Amazon DE furniture, or similar requests to filter products by conditions and deliver the result to Feishu.
---

# Product Daily Report

## Goals and Output

- **Input**: Marketplace (default Amazon DE), category (default Furniture), filter metrics and seller profile (see below).
- **Tools**: SellerSprite MCP `product_node`, `product_research`; Feishu `feishu_doc` (create doc + table), optional local Excel export script.
- **Output**: Top 100 products that meet the filters, presented as a **Feishu cloud doc table**, with the doc link replied in the current conversation (Feishu/OpenClaw). Optionally generate an Excel backup in the workspace.

## Default Filters (fixed in this skill)

| Dimension        | Condition                                                |
|-----------------|----------------------------------------------------------|
| Marketplace     | Amazon DE `marketplace: "DE"`                            |
| Category        | Furniture (first resolve Furniture node via `product_node` for DE) |
| Price           | 8–15 EUR `minPrice: 8, maxPrice: 15`                     |
| Monthly units   | 50–500 `minUnits: 50, maxUnits: 500`                     |
| Variations      | ≤ 8 `maxVariations: 8`                                   |
| Rating          | ≥ 3.5 `minRating: 3.5`                                   |
| Launch date     | From 2022-01-01 onwards                                  |
| Seller location | Mainland China / Hong Kong `sellerNation: "中国,中国香港"` |

Launch date: SellerSprite `product_research` exposes `availableMonth` (single month). Prefer not to send it, or only attempt a lower bound if the API explicitly supports it. Otherwise, filter results client-side by `available_date`, keeping only `available_date >= 2022-01-01`. Fetch additional pages and re-apply the filter until you have 100 rows or run out of results.

## Workflow (strict order)

### 1) Resolve category node

Call SellerSprite MCP **product_node**:

```json
{
  "request": {
    "marketplace": "DE",
    "keyword": "家具"
  }
}
```

From the response, take the Furniture category for DE and its `nodeIdPath` (or `nodeIdPaths`). If multiple child nodes exist, pick the main one or merge multiple `product_research` calls as needed.

### 2) Fetch product list with filters

Call SellerSprite MCP **product_research**, always wrapping parameters under `request`:

- **Required**: `marketplace: "DE"`, category `nodeIdPath` or `nodeIdPaths` (from step 1).
- **Fixed filters**:
  - `minPrice`: 8, `maxPrice`: 15
  - `minUnits`: 50, `maxUnits`: 500
  - `maxVariations`: 8
  - `minRating`: 3.5
  - `sellerNation`: `"中国,中国香港"`
- **Paging**: `size`: 50, `page`: 1, 2, … until you have at least 100 items (or run out). Recommended sort: `order: { "field": "total_units", "desc": true }`.
- **Launch date**: If the API supports a minimal launch month, use 202201; otherwise, omit and post-filter by `available_date` ≥ 2022-01-01.

Example (first page):

```json
{
  "request": {
    "marketplace": "DE",
    "nodeIdPath": "<node path from product_node>",
    "minPrice": 8,
    "maxPrice": 15,
    "minUnits": 50,
    "maxUnits": 500,
    "maxVariations": 8,
    "minRating": 3.5,
    "sellerNation": "中国,中国香港",
    "order": { "field": "total_units", "desc": true },
    "page": 1,
    "size": 50
  }
}
```

Merge data from multiple pages, then filter by `available_date` and keep the first 100 items.

### 3) Table schema (Feishu table / Excel)

Include at least these columns (names can vary slightly as long as meaning is clear):

- ASIN
- Title
- Price (EUR)
- Monthly units
- Variations
- Rating
- Review count
- Launch date (`available_date`)
- Seller country/region
- Product URL (optional: `https://www.amazon.de/dp/{ASIN}`)

### 4) Send to Feishu (OpenClaw + Feishu)

- **Preferred flow**: Use OpenClaw’s **feishu_doc** tool:
  1. **create**: Create a doc with a title like `Product-Daily-DE-Furniture-YYYYMMDD`. **You must pass `owner_open_id`**, taken from the current Feishu user open_id (from OpenClaw session metadata, e.g. `sender_id` for Feishu DM). Without `owner_open_id`, only the bot app owns the doc and the user may not be able to open it.
  2. **create_table**: Insert a table into the doc with 101 rows (1 header + 100 data rows) and as many columns as defined above.
  3. **write_table_cells**: Fill header + 100 rows. If the API limits rows per call, write in multiple batches.
  4. Reply in the **current conversation** with the Feishu doc link. That counts as “sent to Feishu”.

- **Optional Excel backup**: Save the 100 items as JSON (e.g. `workspace/product-daily/products.json`), then from the skill directory run:

  ```bash
  python scripts/export_excel.py -i workspace/product-daily/products.json -o workspace/product-daily/ProductDaily-DE-Furniture.xlsx
  ```

  Tell the user the resulting file path so they can keep a local copy or upload to Feishu Drive manually.

### 5) Configuration & permissions

- **OpenClaw** (`~/.openclaw/openclaw.json`): `channels.feishu.enabled: true`, and do not disable `channels.feishu.tools.doc`. When using the `main` Feishu account, delivery (cron or cross-channel) should include `accountId: "main"` so messages/docs go through the correct account.
- **Feishu doc ownership**: Always pass `owner_open_id` when creating docs. If the session originates from Feishu (DM or group), use the sender’s open_id (e.g. `sender_id`) as `owner_open_id`. If from another channel, ask the user which Feishu open_id should own the doc, or use a configured default.
- **SellerSprite MCP** (`workspace/config/mcporter.json`): Ensure `sellersprite-mcp` is configured and both `product_node` and `product_research` are callable. The environment variable `SELLERSPRITE_SECRET_KEY` must be set in `openclaw.json` under `env`.

## SellerSprite product_research field mapping

Typical list entries include (exact schema may vary): `asin`, `title`/name, `price`, `total_units` (monthly units), `variations` (variation count), `rating`, `reviews`/`ratings` (review count), `available_date` (launch), `seller_nation` (seller country). When building the table, map these fields to the column schema above; if field names differ, match them by meaning (e.g. `reviews` → review count).

## Quality checklist

- [ ] Category comes from `product_node` and corresponds to Furniture under DE.
- [ ] `product_research` parameters match the “Default Filters” and you attempt to fill 100 rows with launch date filtering.
- [ ] The Feishu doc was created with `owner_open_id` and its link was replied in the conversation.
- [ ] Table columns match the schema and data is not misaligned.
