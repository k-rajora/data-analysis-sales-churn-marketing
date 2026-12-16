# Project 1: E-commerce Sales Analysis (SQL)

**Business question:** Where do revenue and profit come from, and where are we losing orders?

**Data:** Synthetic dataset (Jan 2025 to Nov 2026): 1,500 customers, 40 products, 6,000 orders.
**Skills:** joins, aggregations, CTEs, window functions (LAG, RANK, NTILE), RFM segmentation.

## Run it
    python generate_data.py
    python run_queries.py
You can also open `data/shop.db` in DB Browser for SQLite and run `queries.sql` there.

## Key findings
- Revenue for Jan-Nov 2026 was about 30% higher than the same months of 2025, with peaks in Oct-Nov.
- Electronics brings about 65% of revenue but only about 37% of profit (11.8% margin).
- Cash on Delivery orders are cancelled or returned about 24% of the time, against about 10% for UPI.
- "Champions" in the RFM model account for about 64% of revenue.

## Recommendations
1. Promote higher-margin Fashion and Beauty, for example as add-ons to Electronics orders.
2. Offer a small prepaid discount to move Cash on Delivery buyers to UPI, and A/B test it.
3. Run a win-back campaign for the "At risk" segment (about 18% of revenue).
