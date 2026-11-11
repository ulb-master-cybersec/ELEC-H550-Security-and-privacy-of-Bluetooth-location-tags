#!/usr/bin/env python3
"""Descriptive summary of isolated-tag passive BLE scanner output.
Does NOT claim that different addresses belong to the same physical tag.
Example: python3 ble_summarize.py raw/pilot_01.csv
"""
import argparse
import csv
from collections import defaultdict
from datetime import datetime


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_file")
    args = p.parse_args()
    seen = defaultdict(lambda: {"n": 0, "payloads": set(), "first": None, "last": None, "rssi": []})
    with open(args.csv_file, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            addr = row["address_observed"]
            dt = datetime.fromisoformat(row["timestamp_utc"])
            record = seen[addr]
            record["n"] += 1
            record["payloads"].add(row["payload_hex"])
            record["first"] = min(record["first"], dt) if record["first"] else dt
            record["last"] = max(record["last"], dt) if record["last"] else dt
            record["rssi"].append(int(row["rssi_dbm"]))
    print(f"Observed addresses: {len(seen)}")
    print("address, count, payload_variants, first_utc, last_utc, observed_span_s, mean_rssi_dbm")
    for addr, r in sorted(seen.items(), key=lambda kv: kv[1]["first"]):
        span = (r["last"] - r["first"]).total_seconds()
        mean = sum(r["rssi"]) / len(r["rssi"])
        print(f"{addr}, {r['n']}, {len(r['payloads'])}, {r['first'].isoformat()}, "
              f"{r['last'].isoformat()}, {span:.1f}, {mean:.1f}")
    print("WARNING: span is an observed bound, not the actual address rotation period.")
    print("WARNING: a common payload or manufacturer identifier is not proof of tag identity.")


if __name__ == "__main__":
    main()
