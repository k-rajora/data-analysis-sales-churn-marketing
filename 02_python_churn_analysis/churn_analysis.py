# %% [markdown]
# # Customer Churn Analysis
# **Question:** Which customers are leaving, and what should the business do about it?
#
# The data is synthetic, with duplicates, missing values and inconsistent text added on purpose.

# %%
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("customers_raw.csv")
print("Shape:", df.shape)
print("Duplicate rows:", df.duplicated().sum())
print(df.isna().sum()[lambda s: s > 0])
print(df.contract.unique())

# %% [markdown]
# ## 1. Cleaning
# Remove duplicates, standardise contract labels and fill missing total charges
# with monthly charges x tenure.

# %%
df = df.drop_duplicates(subset="customer_id").copy()
df["contract"] = df.contract.str.strip().str.capitalize()
df["total_charges"] = df.total_charges.fillna(df.monthly_charges * df.tenure_months)
df["churned"] = (df.churn == "Yes").astype(int)
df.to_csv("customers_clean.csv", index=False)
print("Clean shape:", df.shape)
print(f"Overall churn rate: {df.churned.mean():.1%}")

# %% [markdown]
# ## 2. What is linked to churn?

# %%
df["tenure_band"] = pd.cut(df.tenure_months, [0, 12, 24, 48, 72], labels=["0-12", "13-24", "25-48", "49-72"])
df["ticket_band"] = df.support_tickets.clip(upper=3).map({0: "0", 1: "1", 2: "2", 3: "3+"})

fig, axes = plt.subplots(2, 2, figsize=(11, 8))
for ax, col in zip(axes.flat, ["contract", "tenure_band", "ticket_band", "payment_method"]):
    rate = df.groupby(col, observed=True).churned.mean() * 100
    print(rate.round(1).to_string(), "\n")
    bars = ax.bar(rate.index.astype(str), rate.values, color="#3b6ea8")
    ax.bar_label(bars, fmt="%.0f%%")
    ax.set_title(f"Churn rate by {col.replace('_', ' ')}")
    ax.set_ylim(0, 55)
plt.tight_layout()
plt.savefig("churn_drivers.png", dpi=130)
plt.show()

# %% [markdown]
# ## 3. High-risk segment
# Month-to-month customers in their first year who raised 2 or more tickets.

# %%
risk = (df.contract == "Month-to-month") & (df.tenure_months <= 12) & (df.support_tickets >= 2)
print(f"High-risk customers: {risk.sum()} ({risk.mean():.1%} of base)")
print(f"Their churn rate: {df[risk].churned.mean():.1%} vs {df[~risk].churned.mean():.1%} for everyone else")
active = df[risk & (df.churned == 0)]
print(f"Still active: {len(active)}, monthly revenue at risk: Rs {active.monthly_charges.sum():,}")
active[["customer_id", "tenure_months", "support_tickets", "monthly_charges"]].to_csv("retention_call_list.csv", index=False)

# %% [markdown]
# ## 4. Recommendations
# 1. Offer month-to-month customers an incentive to move to a yearly plan.
# 2. Escalate a customer's second support ticket, especially in the first year.
# 3. Do not prioritise payment method: cash payers churn only slightly more (33% vs 29% overall).
# 4. Contact the customers in `retention_call_list.csv` first, keeping a control group to measure the effect.
#
# These are associations, not proof of cause, so test each action before rolling it out.
