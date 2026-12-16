# Project 2: Customer Churn Analysis (Python)

**Business question:** Which customers are leaving, and who should the retention team call first?

**Data:** Synthetic, 4,000 customers, with duplicates, missing values and messy text added on purpose.
**Skills:** data cleaning, feature banding, group analysis, visualisation, recommendations.

## Run it
    pip install pandas matplotlib notebook
    python generate_data.py
    jupyter notebook churn_analysis.ipynb

`churn_analysis.py` has the same code for VS Code users.

## Key findings
- Overall churn is 29%.
- Month-to-month customers churn at 44%, against 6% on two-year contracts.
- First-year customers churn at 46%, and those with 3 or more tickets at 47%.
- A high-risk group (month-to-month, first year, 2+ tickets) churns at 64%. 63 of them are still active.

![Churn drivers](churn_drivers.png)
