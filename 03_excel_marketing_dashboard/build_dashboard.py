import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

rng = np.random.default_rng(11)
# channel: spend per campaign per month, cost per click, CTR, conversion rate, order value
ch = {"Google Search": (60000, 18, .045, .045, 1400), "Instagram": (55000, 12, .012, .020, 1300),
      "YouTube": (45000, 9, .006, .009, 1500), "Email": (8000, 4, .030, .050, 1100),
      "Affiliate": (30000, 14, .015, .038, 1250)}

wb = Workbook()
dash, data = wb.active, wb.create_sheet("Data")
dash.title = "Dashboard"
data.append(["Month", "Channel", "Campaign", "Spend (₹)", "Impressions", "Clicks", "Conversions", "Revenue (₹)"])
months = pd.date_range("2026-01-01", periods=11, freq="MS")
for m in months:
    for name, (spend, cpc, ctr, cvr, aov) in ch.items():
        for camp in ["Brand", "Prospecting", "Retargeting"]:
            boost = {"Brand": 1.0, "Prospecting": .8, "Retargeting": 1.2}[camp]
            s = int(spend * rng.uniform(.8, 1.2) * (1.35 if m.month >= 10 else 1))
            clicks = int(s / (cpc * rng.uniform(.9, 1.1)))
            conv = int(clicks * cvr * boost * rng.uniform(.85, 1.15))
            data.append([m.to_pydatetime(), name, camp, s, int(clicks / ctr), clicks, conv,
                         int(conv * aov * rng.uniform(.9, 1.1))])
n = data.max_row
rng_ = lambda c: f"Data!${c}$2:${c}${n}"
INR, NUM, PCT, X = '"₹"#,##0', "#,##0", "0.0%", '0.00"x"'

dash["A1"] = "Marketing Campaign Dashboard, Jan-Nov 2026 (synthetic data)"
dash["A3"], dash["B3"] = "Target ROAS", 3.0
dash["B3"].number_format = X
dash["B3"].comment = Comment("Assumption: minimum acceptable return on ad spend. Change to suit the business.", "Analyst")
dash["A4"], dash["B4"] = "Channel (monthly trend)", "All"
dash["A5"] = "Yellow cells are editable. ROAS = revenue / spend. CPA = spend / conversions."
dv = DataValidation(type="list", formula1='"All,' + ",".join(ch) + '"', allow_blank=False)
dash.add_data_validation(dv)
dv.add("B4")
for c in ("B3", "B4"):
    dash[c].fill = PatternFill("solid", fgColor="FFF2A8")

def header(row, labels):
    for i, t in enumerate(labels, 1):
        cell = dash.cell(row, i, t)
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center")

def put(ref, value, fmt):
    dash[ref] = value
    dash[ref].number_format = fmt

header(10, ["Channel", "Spend", "Impressions", "Clicks", "Conversions", "Revenue",
            "CTR", "Conv. rate", "CPC", "CPA", "ROAS", "Action"])
for r, name in enumerate(ch, 11):
    dash[f"A{r}"] = name
    for col, src, fmt in zip("BCDEF", "DEFGH", [INR, NUM, NUM, NUM, INR]):
        put(f"{col}{r}", f"=SUMIFS({rng_(src)},{rng_('B')},$A{r})", fmt)
    put(f"G{r}", f"=IFERROR(D{r}/C{r},0)", PCT)
    put(f"H{r}", f"=IFERROR(E{r}/D{r},0)", PCT)
    put(f"I{r}", f"=IFERROR(B{r}/D{r},0)", INR)
    put(f"J{r}", f"=IFERROR(B{r}/E{r},0)", INR)
    put(f"K{r}", f"=IFERROR(F{r}/B{r},0)", X)
    dash[f"L{r}"] = f'=IF(K{r}>=$B$3*1.2,"Scale",IF(K{r}>=$B$3,"Keep","Fix or cut"))'
    dash[f"L{r}"].alignment = Alignment(horizontal="center")

header(7, ["Total spend", "Total revenue", "ROAS", "Conversions", "CPA"])
put("A8", "=SUM(B11:B15)", INR)
put("B8", "=SUM(F11:F15)", INR)
put("C8", "=IFERROR(B8/A8,0)", X)
put("D8", "=SUM(E11:E15)", NUM)
put("E8", "=IFERROR(A8/D8,0)", INR)

header(18, ["Month", "Spend", "Revenue", "ROAS"])
crit = 'IF($B$4="All","*",$B$4)'
for r, m in enumerate(months, 19):
    put(f"A{r}", m.to_pydatetime(), "mmm yyyy")
    put(f"B{r}", f"=SUMIFS({rng_('D')},{rng_('A')},$A{r},{rng_('B')},{crit})", INR)
    put(f"C{r}", f"=SUMIFS({rng_('H')},{rng_('A')},$A{r},{rng_('B')},{crit})", INR)
    put(f"D{r}", f"=IFERROR(C{r}/B{r},0)", X)

def style(chart, title, anchor):
    chart.title, chart.roundedCorners = title, False
    chart.title.overlay = False
    chart.x_axis.delete = chart.y_axis.delete = False
    chart.width, chart.height = 18, 7.5
    if chart.legend:
        chart.legend.position, chart.legend.overlay = "b", False
    dash.add_chart(chart, anchor)

bar = BarChart()
bar.add_data(Reference(dash, min_col=11, min_row=10, max_row=15), titles_from_data=True)
bar.set_categories(Reference(dash, min_col=1, min_row=11, max_row=15))
bar.legend = None
style(bar, "ROAS by channel", "F18")
line = LineChart()
line.add_data(Reference(dash, min_col=2, max_col=3, min_row=18, max_row=29), titles_from_data=True)
line.set_categories(Reference(dash, min_col=1, min_row=19, max_row=29))
line.x_axis.number_format = "mmm"
for s in line.series:
    s.smooth = False
style(line, "Monthly spend and revenue (selected channel)", "F35")

for ws in (dash, data):
    for row in ws.iter_rows():
        for c in row:
            f = c.font
            c.font = Font(name="Arial", bold=f.bold, color=f.color)
dash["A1"].font = Font(name="Arial", bold=True, size=16, color="1F4E78")
for col, w in zip("ABCDEFGHIJKL", [26, 16, 15, 13, 13, 15, 9, 11, 9, 10, 9, 12]):
    dash.column_dimensions[col].width = w
for col in "ABCDEFGH":
    data.column_dimensions[col].width = 16
    for c in data[col][1:]:
        c.number_format = {"A": "mmm yyyy", "D": INR, "H": INR}.get(col, "General" if col in "BC" else NUM)
for c in data[1]:
    c.font = Font(name="Arial", bold=True)
data.freeze_panes = "A2"
data.auto_filter.ref = data.dimensions
dash.page_setup.orientation = "landscape"
dash.sheet_properties.pageSetUpPr.fitToPage = True
wb.save("marketing_dashboard.xlsx")
