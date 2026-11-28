"""Create the deterministic, fully synthetic demonstration dataset."""
import csv
from datetime import date
from pathlib import Path

OUTPUT = Path(__file__).with_name("sample_data.csv")
categories = ["Accessories", "Home", "Office", "Outdoor", "Technology"]
regions = ["North", "South", "East", "West"]
records = []
for i in range(1, 181):
    month = ((i * 5) % 12) + 1
    day = 1 + ((i * 7) % 27)
    category = categories[(i * 3 + i // 11) % len(categories)]
    gross = 140 + (i * 61) % 760
    discount = [0, 0.03, 0.05, 0.08, 0.10][i % 5]
    net_sales = round(gross * (1 - discount), 2)
    cost = round(net_sales * (0.57 + (i % 13) / 100), 2)
    records.append({
        "order_id": f"SYN-{i:04d}",
        "order_date": date(2025, month, day).isoformat(),
        "region": regions[(i * 3) % len(regions)],
        "category": category,
        "net_sales": f"{net_sales:.2f}",
        "cost": f"{cost:.2f}",
        "units": str(1 + (i * 3) % 6),
    })
# Deliberate examples allow the quality gate to be demonstrated.
duplicate = dict(records[0]); duplicate["net_sales"] = "325.00"; records.append(duplicate)
records.append({"order_id":"SYN-0182","order_date":"2025-10-02","region":"South","category":"Office","net_sales":"225.00","cost":"150.00","units":"0"})
records.append({"order_id":"SYN-0183","order_date":"2025-13-40","region":"East","category":"Home","net_sales":"180.00","cost":"115.00","units":"2"})
records.append({"order_id":"SYN-0184","order_date":"2025-11-15","region":"West","category":"Outdoor","net_sales":"240.00","cost":"-12.00","units":"3"})
with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["order_id","order_date","region","category","net_sales","cost","units"])
    writer.writeheader(); writer.writerows(records)
print(f"Wrote {len(records)} synthetic rows to {OUTPUT}")

