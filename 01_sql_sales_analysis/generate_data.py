"""Creates a synthetic e-commerce dataset (CSV files + SQLite database)."""
import sqlite3
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

cities = [("Delhi", "Delhi"), ("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"),
          ("Bengaluru", "Karnataka"), ("Lucknow", "Uttar Pradesh"), ("Agra", "Uttar Pradesh"),
          ("Jaipur", "Rajasthan"), ("Chennai", "Tamil Nadu"), ("Hyderabad", "Telangana"),
          ("Kolkata", "West Bengal")]
city_p = [.17, .16, .08, .15, .08, .05, .07, .08, .09, .07]
n_cust = 1500
idx = rng.choice(len(cities), n_cust, p=city_p)
customers = pd.DataFrame({
    "customer_id": np.arange(1, n_cust + 1),
    "city": [cities[i][0] for i in idx],
    "state": [cities[i][1] for i in idx],
})

# category: (price range in INR, margin range, demand weight)
cats = {"Electronics": ((1500, 25000), (.08, .15), .18), "Fashion": ((400, 3500), (.35, .55), .32),
        "Home & Kitchen": ((300, 6000), (.22, .35), .22), "Beauty": ((150, 1500), (.40, .60), .18),
        "Books": ((150, 900), (.15, .25), .10)}
rows = []
for cat, ((lo, hi), (mlo, mhi), _) in cats.items():
    for i in range(1, 9):
        price = int(rng.uniform(lo, hi))
        rows.append((len(rows) + 1, f"{cat} Item {i}", cat, price, int(price * (1 - rng.uniform(mlo, mhi)))))
products = pd.DataFrame(rows, columns=["product_id", "product_name", "category", "unit_price", "unit_cost"])

# orders: gradual growth plus an Oct-Nov festive spike
days = pd.date_range("2025-01-01", "2026-11-30")
w = np.linspace(1, 1.6, len(days)) * np.where(days.month.isin([10, 11]), 1.7, 1.0)
n_ord = 6000
pop = rng.gamma(0.8, 1.0, n_cust)  # some customers buy far more often than others
orders = pd.DataFrame({
    "customer_id": rng.choice(customers.customer_id, n_ord, p=pop / pop.sum()),
    "order_date": np.sort(rng.choice(days, n_ord, p=w / w.sum())),
    "payment_method": rng.choice(["UPI", "Card", "Cash on Delivery", "Net Banking"], n_ord, p=[.45, .22, .26, .07]),
})
orders.insert(0, "order_id", np.arange(1, n_ord + 1))
cod = (orders.payment_method == "Cash on Delivery").to_numpy()
r = rng.random(n_ord)
orders["status"] = np.where(r < np.where(cod, .12, .03), "Cancelled",
                   np.where(r < np.where(cod, .24, .09), "Returned", "Delivered"))
orders["order_date"] = orders.order_date.dt.strftime("%Y-%m-%d")

prod_w = products.category.map({k: v[2] / 8 for k, v in cats.items()}).to_numpy()
items = []
for oid in orders.order_id:
    k = rng.choice([1, 2, 3], p=[.62, .27, .11])
    for pid in rng.choice(products.product_id, k, replace=False, p=prod_w / prod_w.sum()):
        items.append((len(items) + 1, oid, pid, int(rng.choice([1, 2, 3], p=[.78, .17, .05]))))
order_items = pd.DataFrame(items, columns=["item_id", "order_id", "product_id", "quantity"])

con = sqlite3.connect("data/shop.db")
for name, df in [("customers", customers), ("products", products), ("orders", orders), ("order_items", order_items)]:
    df.to_csv(f"data/{name}.csv", index=False)
    df.to_sql(name, con, index=False, if_exists="replace")
con.close()
print({"customers": len(customers), "orders": len(orders), "order_items": len(order_items)})
