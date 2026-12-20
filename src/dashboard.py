
import csv
import html
from pathlib import Path

INPUT_FILE = Path("seo_opportunities.csv")
OUTPUT_FILE = Path("dashboard.html")


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "seo_opportunities.csv not found. "
            "Run seo_analyzer.py first."
        )

    with INPUT_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        rows = list(csv.DictReader(file))

    high = sum(r["priority"] == "High" for r in rows)
    medium = sum(r["priority"] == "Medium" for r in rows)
    total = len(rows)
    impressions = sum(
        float(r.get("impressions", 0) or 0) for r in rows
    )

    table_rows = ""

    for r in rows:
        query = html.escape(r.get("query", ""))
        priority = html.escape(r.get("priority", "Low"))
        opportunity = html.escape(r.get("opportunity", ""))
        recommendation = html.escape(
            r.get("recommendation", "")
        )

        table_rows += f"""
        <tr>
          <td>{query}</td>
          <td>{r.get("clicks", 0)}</td>
          <td>{r.get("impressions", 0)}</td>
          <td>{r.get("ctr_percent", 0)}%</td>
          <td>{r.get("position", 0)}</td>
          <td><span class="badge {priority.lower()}">
              {priority}</span></td>
          <td>{opportunity}</td>
          <td>{recommendation}</td>
        </tr>
        """

    if not rows:
        table_rows = """
        <tr><td colspan="8">No opportunities found.</td></tr>
        """

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SEO Intelligence Dashboard</title>
<style>
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  padding: 20px;
  font-family: Arial, sans-serif;
  background: #f3f5f9;
  color: #202938;
}}
header {{
  background: #172554;
  color: white;
  padding: 24px;
  border-radius: 14px;
  margin-bottom: 20px;
}}
header h1 {{ margin: 0 0 8px; }}
header p {{ margin: 0; color: #cbd5e1; }}
.cards {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin-bottom: 22px;
}}
.card {{
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px #0000000d;
}}
.card h2 {{ margin: 0; font-size: 30px; }}
.card p {{ color: #64748b; margin-bottom: 0; }}
.high {{ color: #dc2626; }}
.medium {{ color: #d97706; }}
.total {{ color: #2563eb; }}
.panel {{
  background: white;
  padding: 18px;
  border-radius: 12px;
  overflow: hidden;
}}
input {{
  width: 100%;
  padding: 13px;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  margin: 12px 0 18px;
  font-size: 16px;
}}
button {{
  background: #2563eb;
  color: white;
  border: 0;
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
}}
.table-wrap {{ overflow-x: auto; }}
table {{
  border-collapse: collapse;
  width: 100%;
  min-width: 850px;
  font-size: 13px;
}}
th, td {{
  text-align: left;
  padding: 12px;
  border-bottom: 1px solid #e2e8f0;
}}
th {{ background: #f8fafc; }}
.badge {{
  padding: 5px 9px;
  border-radius: 20px;
  font-weight: bold;
}}
.badge.high {{ background: #fee2e2; }}
.badge.medium {{ background: #fef3c7; }}
.badge.low {{ background: #e2e8f0; }}
footer {{
  color: #64748b;
  text-align: center;
  padding: 20px;
  font-size: 12px;
}}
@media (max-width: 650px) {{
  body {{ padding: 12px; }}
  .cards {{ grid-template-columns: 1fr; }}
  header {{ padding: 18px; }}
}}
</style>
</head>
<body>
<header>
  <h1>SEO Intelligence Dashboard</h1>
  <p>AI-ready SEO analysis and opportunity tracking</p>
</header>

<section class="cards">
  <div class="card">
    <h2 class="total">{total}</h2>
    <p>Total opportunities</p>
  </div>
  <div class="card">
    <h2 class="high">{high}</h2>
    <p>High priority</p>
  </div>
  <div class="card">
    <h2 class="medium">{medium}</h2>
    <p>Medium priority</p>
  </div>
</section>

<section class="panel">
  <h2>SEO Opportunities</h2>
  <p>Total impressions across identified opportunities:
     <strong>{impressions:,.0f}</strong></p>
  <input id="search" type="search"
    placeholder="Search keywords or recommendations..."
    oninput="filterRows()">
  <button onclick="downloadCSV()">Download CSV report</button>
  <div class="table-wrap">
    <table id="report">
      <thead>
        <tr>
          <th>Query</th><th>Clicks</th><th>Impressions</th>
          <th>CTR</th><th>Position</th><th>Priority</th>
          <th>Opportunity</th><th>Recommendation</th>
        </tr>
      </thead>
      <tbody>{table_rows}</tbody>
    </table>
  </div>
</section>

<footer>
  SEO Intelligence Toolkit | Version 1.0
</footer>

<script>
function filterRows() {{
  const term = document.getElementById("search")
    .value.toLowerCase();
  document.querySelectorAll("#report tbody tr")
    .forEach(row => {{
      row.style.display = row.innerText.toLowerCase()
        .includes(term) ? "" : "none";
    }});
}}

function downloadCSV() {{
  const table = document.getElementById("report");
  const lines = Array.from(table.rows).map(row =>
    Array.from(row.cells).map(cell =>
      '"' + cell.innerText.replace(/"/g, '""') + '"'
    ).join(",")
  );
  const blob = new Blob([lines.join("\\n")],
    {{type: "text/csv;charset=utf-8;"}});
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "seo_dashboard_report.csv";
  link.click();
  URL.revokeObjectURL(url);
}}
</script>
</body>
</html>"""

    OUTPUT_FILE.write_text(page, encoding="utf-8")

    print("SEO DASHBOARD GENERATED SUCCESSFULLY")
    print(f"Opportunities: {total}")
    print(f"High priority: {high}")
    print(f"Medium priority: {medium}")
    print(f"Dashboard: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
