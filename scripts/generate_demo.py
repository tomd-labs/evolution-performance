"""Generate a reproducible synthetic multi-year demo, including absent days."""
import csv
import math
from datetime import date, timedelta
from pathlib import Path


def main():
    path = Path(__file__).resolve().parents[1] / "data" / "long_demo.csv"
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["date","sleep_hours","hrv_ms","resting_hr_bpm","training_load","vo2max","ftp_w"])
        start = date(2025, 10, 1)
        for i in range(405):
            if i % 31 == 12 or 120 <= i <= 127:
                continue
            stamp = start + timedelta(days=i)
            writer.writerow([
                stamp,
                "" if i < 398 and i % 19 == 5 else round(7.3 + .65*math.sin(i*.65), 2),
                "" if i < 398 and i % 17 == 9 else round(51 + 5*math.sin(i*.24) + i*.023, 1),
                round(55 + 1.8*math.cos(i*.4) - i*.01, 1),
                "" if i < 398 and i % 23 == 7 else round([0,120,80,165,0,200,100][i%7]*(1+i*.0007), 1),
                round(52+(i//14)*.15, 1) if i%14==0 or i==404 else "",
                round(230+(i//28)*2.0, 1) if i%28==0 or i==404 else "",
            ])
    print(f"Synthetic dataset written: {path}")


if __name__ == "__main__":
    main()
