"""Creates a deliberately messy synthetic subscription dataset."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
n = 4000
contract = rng.choice(["Month-to-month", "One year", "Two year"], n, p=[.55, .25, .20])
tenure = np.where(contract == "Month-to-month", rng.integers(1, 48, n), rng.integers(6, 73, n))
internet = rng.choice(["Fiber", "DSL", "No internet"], n, p=[.45, .38, .17])
base = np.select([internet == "Fiber", internet == "DSL"], [950, 650], 300)
charges = np.round(base + rng.normal(0, 90, n)).astype(int)
tickets = rng.poisson(1.1, n)
payment = rng.choice(["Auto-pay", "UPI", "Card", "Cash"], n, p=[.28, .32, .22, .18])

z = (-1.9 + 1.3 * (contract == "Month-to-month") - 1.0 * (contract == "Two year")
     - 0.03 * tenure + 0.42 * tickets + 0.0022 * (charges - 650) + 0.5 * (payment == "Cash") + 0.3)
churn = np.where(rng.random(n) < 1 / (1 + np.exp(-z)), "Yes", "No")

df = pd.DataFrame({"customer_id": [f"C{i:05d}" for i in range(n)], "contract": contract,
                   "tenure_months": tenure, "internet_service": internet, "monthly_charges": charges,
                   "total_charges": (charges * tenure).astype(float), "support_tickets": tickets,
                   "payment_method": payment, "churn": churn})

# inject real-world problems to clean
df.loc[rng.choice(n, 90, replace=False), "total_charges"] = np.nan
messy = rng.choice(n, 200, replace=False)
df.loc[messy, "contract"] = df.loc[messy, "contract"].str.upper() + " "
df = pd.concat([df, df.sample(60, random_state=1)]).sample(frac=1, random_state=2)
df.to_csv("customers_raw.csv", index=False)
print(df.shape)
