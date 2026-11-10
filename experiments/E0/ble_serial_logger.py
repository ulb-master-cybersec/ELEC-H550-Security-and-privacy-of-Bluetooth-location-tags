#!/usr/bin/env python3
"""Capture ESP32-S3 BLE scan reports as an append-only CSV.
Requires: python3 -m pip install pyserial
Example: python3 ble_serial_logger.py --port /dev/ttyACM0 --session pilot_01 \
    --output raw/pilot_01.csv
"""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import time

import serial

FIELDS = [
    "session_id", "timestamp_utc", "timestamp_monotonic_ns", "device_ms",
    "address_observed", "address_type", "rssi_dbm", "adv_type",
    "adv_length_bytes", "payload_hex", "payload_scope",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, help="Serial port e.g. /dev/ttyACM0 or COM4")
    parser.add_argument("--session", required=True, help="Session label, no tag identity here")
    parser.add_argument("--output", required=True, help="New CSV path: never overwrite raw data")
    parser.add_argument("--baud", type=int, default=115200)
    args = parser.parse_args()
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    rejected = 0
    # 'x' fails if a file already exists to protect immutable source data.
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        try:
            with serial.Serial(args.port, args.baud, timeout=2) as conn:
                print(f"Capturing {args.session} from {args.port} -> {path} (Ctrl+C ends)")
                last_flush = time.monotonic()
                while True:
                    raw = conn.readline()
                    host_utc = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
                    host_mono = time.monotonic_ns()
                    if not raw:
                        continue
                    line = raw.decode("utf-8", errors="replace").strip()
                    if line.startswith("#"):
                        print(line)
                        continue
                    if not line.startswith("ADV,"):
                        rejected += 1
                        continue
                    cols = line.split(",", 7)
                    if len(cols) != 8:
                        rejected += 1
                        continue
                    _, dev_ms, addr, addr_type, rssi, adv_type, adv_len, payload = cols
                    if not payload or len(payload) % 2 or any(c not in "0123456789ABCDEFabcdef" for c in payload):
                        rejected += 1
                        continue
                    try:
                        int(dev_ms); int(addr_type); int(rssi); int(adv_type); int(adv_len)
                    except ValueError:
                        rejected += 1
                        continue
                    writer.writerow([
                        args.session, host_utc, host_mono, dev_ms, addr, addr_type,
                        rssi, adv_type, adv_len, payload.upper(), "host_scan_report"
                    ])
                    count += 1
                    if time.monotonic() - last_flush >= 2:
                        f.flush()
                        last_flush = time.monotonic()
                        if count % 100 == 0:
                            print(f"{count} rows; malformed/other lines={rejected}", end="\r", flush=True)
        except KeyboardInterrupt:
            pass
        finally:
            f.flush()
    print(f"\nFinished: {count} reports saved, {rejected} non-data or malformed lines. File: {path}")
    print("NEXT: preserve this file unchanged; calculate its SHA-256 hash.")


if __name__ == "__main__":
    main()
