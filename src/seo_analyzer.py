import csv
import argparse
from pathlib import Path


def normalize_header(header):
    return header.strip().lower().replace(" ", "_")


def parse_number(value, default=0.0):
    try:
        return float(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return default


def analyze_seo(input_file, output_file):
    opportunities = []

    with open(input_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("The input CSV has no column headers.")

        for original_row in reader:
            row = {
                normalize_header(key): value
                for key, value in original_row.items()
                if key is not None
            }

            query = (
                row.get("query")
                or row.get("top_queries")
                or row.get("top_query")
                or row.get("top_pages")
                or row.get("page")
                or ""
            ).strip()

            if not query:
                continue

            clicks = parse_number(row.get("clicks"))
            impressions = parse_number(row.get("impressions"))
            position = parse_number(row.get("position"))

            if impressions <= 0:
                continue

            raw_ctr = str(row.get("ctr", "")).strip()

            if raw_ctr.endswith("%"):
                ctr = parse_number(raw_ctr[:-1]) / 100
            elif raw_ctr:
                ctr = parse_number(raw_ctr)
                if ctr > 1:
                    ctr /= 100
            else:
                ctr = clicks / impressions

            reasons = []
            priority = "Low"

            # Opportunity 1: High impressions and low CTR
            if impressions >= 100 and ctr < 0.02:
                reasons.append("High impressions but low CTR")
                priority = "High"

            # Opportunity 2: Keywords ranking between positions 5 and 20
            if 5 <= position <= 20:
                reasons.append("Keyword ranking between positions 5 and 20")
                if priority != "High":
                    priority = "Medium"

            # Opportunity 3: Declining clicks, when comparison data exists
            previous_clicks = row.get("previous_clicks")

            if previous_clicks not in (None, ""):
                old_clicks = parse_number(previous_clicks)

                if old_clicks > 0 and clicks < old_clicks * 0.8:
                    reasons.append("Clicks declined by more than 20%")
                    priority = "High"

            if not reasons:
                continue

            recommendation = []

            if "High impressions but low CTR" in reasons:
                recommendation.append(
                    "Improve title tags and meta descriptions"
                )

            if "Keyword ranking between positions 5 and 20" in reasons:
                recommendation.append(
                    "Improve content depth and internal linking"
                )

            if "Clicks declined by more than 20%" in reasons:
                recommendation.append(
                    "Investigate ranking and traffic changes"
                )

            opportunities.append({
                "query": query,
                "clicks": round(clicks, 2),
                "impressions": round(impressions, 2),
                "ctr_percent": round(ctr * 100, 2),
                "position": round(position, 2),
                "priority": priority,
                "opportunity": "; ".join(reasons),
                "recommendation": "; ".join(recommendation)
            })

    priority_order = {"High": 0, "Medium": 1, "Low": 2}

    opportunities.sort(
        key=lambda item: (
            priority_order[item["priority"]],
            -item["impressions"]
        )
    )

    fieldnames = [
        "query",
        "clicks",
        "impressions",
        "ctr_percent",
        "position",
        "priority",
        "opportunity",
        "recommendation"
    ]

    with open(output_file, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(opportunities)

    print("\nSEO ANALYSIS COMPLETE")
    print("---------------------")
    print(f"Opportunities found: {len(opportunities)}")
    print(f"High priority: {sum(x['priority'] == 'High' for x in opportunities)}")
    print(f"Medium priority: {sum(x['priority'] == 'Medium' for x in opportunities)}")
    print(f"Report saved to: {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Analyze Google Search Console CSV exports."
    )

    parser.add_argument(
        "--input",
        default="data/sample_gsc.csv",
        help="Path to the input CSV file."
    )

    parser.add_argument(
        "--output",
        default="seo_opportunities.csv",
        help="Path to the output report."
    )

    args = parser.parse_args()

    analyze_seo(Path(args.input), Path(args.output))
