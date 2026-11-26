#!/usr/bin/env python3
"""Reproduce the descriptive measurements in the group's E2_01 lab report."""

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from statistics import median
from zipfile import ZipFile


CSV_NAME = 'E2_01.csv'
CSV_SHA256 = '66e052c717a3c722881eca653751d0882f91d8bfe76ac861bc87945499aabfad'
HEADER = (
    b'session_id,timestamp_utc,timestamp_monotonic_ns,device_ms,address_observed,'
    b'address_type,rssi_dbm,adv_type,adv_length_bytes,payload_hex,payload_scope'
)
ADDRESS = re.compile(rb'[0-9a-f]{2}(?::[0-9a-f]{2}){5}')
FIND_MY = bytes.fromhex('FF4C001219')
SECOND = 10**9


@dataclass(frozen=True)
class Observation:
    utc: str
    monotonic_ns: int
    rssi: int
    advertisement: bytes


def long_find_my(payload):
    """Read the 31-byte manufacturer-specific AD structure used in E2."""
    offset = 0
    while offset < len(payload):
        size = payload[offset]
        end = offset + 1 + size
        if size == 0 or end > len(payload):
            break
        if size == 30 and payload[offset + 1:offset + 6] == FIND_MY:
            return payload[offset:end]
        offset = end
    return None


def read_session(stream):
    checks = Counter()
    observations = defaultdict(list)
    matching_address_fields = set()
    digest = hashlib.sha256()
    header = stream.readline()
    if header.rstrip(b'\r\n') != HEADER:
        raise ValueError('Unexpected CSV header for E2_01.')
    digest.update(header)
    start = previous = None
    longest_gap = 0

    # The E2_01 logger writes eleven unquoted, comma-separated fields.
    for line_number, raw in enumerate(stream, start=2):
        digest.update(raw)
        fields = raw.rstrip(b'\r\n').split(b',')
        if len(fields) != 11 or fields[0] != b'E2_01' or fields[-1] != b'host_scan_report':
            raise ValueError(f'Unexpected E2_01 record at CSV line {line_number}.')
        try:
            utc = fields[1].decode('ascii')
            datetime.fromisoformat(utc)
            mono, device_ms = map(int, fields[2:4])
            address = fields[4].lower()
            _, rssi, _, declared_length = map(int, fields[5:9])
            payload = bytes.fromhex(fields[9].decode('ascii'))
        except (ValueError, UnicodeError) as error:
            raise ValueError(f'Invalid field at CSV line {line_number}.') from error

        valid_address = ADDRESS.fullmatch(address) is not None
        valid_length = len(payload) == declared_length
        checks['ble_reports'] += 1
        checks['malformed_address_fields'] += not valid_address
        checks['payload_length_mismatches'] += not valid_length
        if previous is None:
            start = (utc, mono, device_ms)
        else:
            gap = mono - previous[1]
            longest_gap = max(longest_gap, gap)
            checks['host_monotonic_decreases'] += gap < 0
            checks['host_utc_decreases'] += utc < previous[0]
            checks['device_ms_decreases'] += device_ms < previous[2]
        previous = (utc, mono, device_ms)

        if FIND_MY in payload:
            advertisement = long_find_my(payload)
            if advertisement is not None:
                checks['find_my_format_reports'] += 1
                matching_address_fields.add(address)
                if valid_address and valid_length:
                    observations[address].append(Observation(utc, mono, rssi, advertisement))

    if digest.hexdigest() != CSV_SHA256:
        raise ValueError('The CSV checksum differs from the group’s E2_01 capture.')
    count = sum(map(len, observations.values()))
    summary = {
        **checks,
        'csv_sha256': digest.hexdigest(),
        'first_report_utc': start[0],
        'last_report_utc': previous[0],
        'capture_span_s': (datetime.fromisoformat(previous[0]) - datetime.fromisoformat(start[0])).total_seconds(),
        'longest_logged_gap_s': longest_gap / SECOND,
        'find_my_format_address_field_values': len(matching_address_fields),
        'valid_find_my_reports': count,
        'valid_find_my_addresses': len(observations),
    }
    return summary, observations


def changes(rows):
    return [(a, b) for a, b in zip(rows, rows[1:]) if a.advertisement[-1] != b.advertisement[-1]]


def elapsed(a, b):
    return (b.monotonic_ns - a.monotonic_ns) / SECOND


def differences(a, b):
    return [index for index, (left, right) in enumerate(zip(a, b)) if left != right]


def describe_series(rows, byte_changes):
    return {
        'reports': len(rows),
        'first_utc': rows[0].utc,
        'last_utc': rows[-1].utc,
        'observed_span_s': (datetime.fromisoformat(rows[-1].utc) - datetime.fromisoformat(rows[0].utc)).total_seconds(),
        'median_rssi_dbm': median(row.rssi for row in rows),
        'median_reception_gap_s': median(elapsed(a, b) for a, b in zip(rows, rows[1:])),
        'distinct_payloads_without_final_byte': len({row.advertisement[:-1] for row in rows}),
        'final_byte_changes': len(byte_changes),
    }


def summarize_transition(summary, observations):
    # Rank the address groups from this controlled capture by report count.
    keys = sorted(observations, key=lambda addr: (-len(observations[addr]), addr))
    if len(keys) < 2:
        raise ValueError('The capture has fewer than two qualifying address groups.')
    first, second = sorted(keys[:2], key=lambda addr: observations[addr][0].monotonic_ns)
    a, b = observations[first], observations[second]
    before, after = a[-1], b[0]
    if before.monotonic_ns >= after.monotonic_ns:
        raise ValueError('The two observed address groups overlap in time.')

    local_a = [row for row in a if 0 <= elapsed(row, before) < 60]
    local_b = [row for row in b if 0 <= elapsed(after, row) < 60]
    changes_a, changes_b = changes(a), changes(b)
    intervals = [elapsed(left[1], right[1]) for series in (changes_a, changes_b)
                 for left, right in zip(series, series[1:])]
    demo_change = next(pair for pair in changes_a if differences(pair[0].advertisement, pair[1].advertisement) == [30])
    old_address = bytes.fromhex(first.decode('ascii').replace(':', ''))
    new_address = bytes.fromhex(second.decode('ascii').replace(':', ''))
    transition = {
        'observed_gap_s': elapsed(before, after),
        'address_offsets_changed': differences(old_address, new_address),
        'payload_offsets_changed': differences(before.advertisement, after.advertisement),
        'window_A_reports': len(local_a),
        'window_B_reports': len(local_b),
        'window_A_median_rssi_dbm': median(row.rssi for row in local_a),
        'window_B_median_rssi_dbm': median(row.rssi for row in local_b),
        'other_find_my_reports_within_5_min_of_last_A': sum(
            abs(elapsed(before, row)) < 300
            for key in keys[2:] for row in observations[key]
        ),
    }
    results = {
        'capture': summary,
        'A': describe_series(a, changes_a),
        'B': describe_series(b, changes_b),
        'transition': transition,
        'final_byte': {
            'changes': len(changes_a) + len(changes_b),
            'intervals': len(intervals),
            'median_interval_s': median(intervals),
            'longest_interval_s': max(intervals),
        },
    }
    return results, demo_change


def plot_comparison(path, results, example):
    import matplotlib

    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch, Rectangle

    stable, changed = '#dce9f2', '#be5729'
    fig, axes = plt.subplots(2, 1, figsize=(10.6, 4.8))
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.16, top=0.80, hspace=0.95)
    fig.suptitle('Two kinds of change in our AirTag capture', x=0.08, y=0.95,
                 ha='left', fontsize=19, fontweight='bold')
    transition = results['transition']
    gap = transition['observed_gap_s']
    panels = [
        ('Final-byte change within address A',
         'Address A → A', [], differences(example[0].advertisement, example[1].advertisement)),
        ('Transition between address A and address B',
         f'Address A → B  |  {gap:.2f} s between recorded receptions',
         transition['address_offsets_changed'], transition['payload_offsets_changed']),
    ]
    for ax, (title, detail, address_changes, payload_changes) in zip(axes, panels):
        ax.set_xlim(0, 40)
        ax.set_ylim(0, 1.45)
        ax.axis('off')
        ax.text(0, 1.4, title, ha='left', fontsize=13, fontweight='bold')
        ax.text(0, 1.08, detail, ha='left', fontsize=10, color='#31465a')
        for offset, count, positions in ((0, 6, address_changes), (8, 31, payload_changes)):
            for index in range(count):
                ax.add_patch(Rectangle((offset + index, 0.30), 0.87, 0.55,
                                       facecolor=changed if index in positions else stable,
                                       edgecolor='none'))
        for x, label in ((0, 'BLE address'), (8, 'Format/status (0–6)'),
                         (15, 'Payload bytes 7–29'), (38.45, '30')):
            ax.text(x, 0.13, label, fontsize=9, ha='center' if x > 38 else 'left', va='top')
    fig.legend(handles=[Patch(color=stable, label='Unchanged byte'),
                        Patch(color=changed, label='Changed byte')],
               loc='lower left', bbox_to_anchor=(0.075, 0.02), frameon=False, ncol=2)
    fig.savefig(path, dpi=220, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture', type=Path, help='E2_01.zip or the extracted E2_01.csv')
    parser.add_argument('--figure', type=Path, help='Render the comparison figure (requires matplotlib)')
    args = parser.parse_args()
    try:
        if args.capture.suffix.lower() == '.zip':
            with ZipFile(args.capture) as archive, archive.open(CSV_NAME) as stream:
                summary, observations = read_session(stream)
        else:
            with args.capture.open('rb') as stream:
                summary, observations = read_session(stream)
        results, example = summarize_transition(summary, observations)
        if args.figure:
            plot_comparison(args.figure, results, example)
    except (OSError, KeyError, ValueError, ImportError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')
    json.dump(results, sys.stdout, indent=2)
    print()


if __name__ == '__main__':
    main()
