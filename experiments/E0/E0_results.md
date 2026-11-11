# E0 — First Results: Passive BLE Scanner Validation

**Course:** ELEC-H550 — Security and Privacy of Bluetooth Location Tags  
**Capture date:** 11 November 2026  
**Session:** `E0_01`  
**Receiver:** One ESP32-S3 running our `BLE_Linkability_Scanner.ino` passive BLE sketch  
**Raw evidence:** `experiments/E0/raw/E0_01.csv` (retained locally; excluded by repository `.gitignore`)

## 1. Objective

We evaluated whether an unpaired ESP32-S3 acting as a passive BLE observer could save timestamped advertisement reports and reveal changes associated with the controlled introduction and removal of our group-owned Apple AirTag. This is a scanner-validation experiment, **not** a demonstration of reidentification across address rotations or access to owner location reports.

## 2. Setup and procedure

We scanned continuously and logged BLE advertisements on the connected computer. The scanner was configured for passive scanning, with active scan requests and GATT connections disabled, nominal scan interval 100 ms, scan window 80 ms, and duplicate filtering requested off. We kept one scanner stationary. We recorded the actual timer stages as follows:

| Phase | User-recorded elapsed-time boundary | Intended condition |
|---|---|---|
| Baseline | 00:00.00–02:20.48 | AirTag outside intended reception area |
| Target present | 02:20.48–07:47.13 | AirTag placed about 1 m from scanner |
| Control | 07:47.13–10:01.04 | AirTag removed from measurement position |

The CSV spans **602.484 seconds** from its first to last record (15:06:10.438–15:16:12.922 UTC). This differs by about 1.44 seconds from the manually timed 10:01.04 experiment, so our phase splits use the manually reported elapsed boundaries **approximately anchored to the first CSV record**. Accurate event wall-clock timestamps were not included in the CSV. We have not inferred exact event times from radio data alone.

## 3. Data integrity and collection quality

- SHA-256: `4af04e596019ac2365a6daa81304bd9cf6f86af65bbcda76ba65fd5df4696dd9` (verified against the supplied checksum).
- **30,946** timestamped BLE scanning reports; **32** distinct observed addresses.
- All 11 CSV columns are populated in the imported rows, including timestamps, address/type, RSSI and raw payload in hexadecimal form.
- The capture includes only host/controller scanning reports, not a loss-free PHY packet trace. The raw CSV cannot reveal how many malformed serial lines the logger rejected, if any.
- There were two outlying `device_ms` readings inconsistent with the otherwise approximately monotonic scanner clock; we used host UTC/monotonic arrival timestamps for phase analysis. This did not materially affect the 10-minute phase totals.

## 4. Results by phase

| Phase | Total reports | Distinct addresses | Apple manufacturer reports | Find My-format candidate reports | Candidate median RSSI |
|---|---:|---:|---:|---:|---:|
| Baseline | 7,038 | 19 | 77 | 18 | -95.0 dBm |
| Target Present | 17,483 | 19 | 243 | 114 | -66.0 dBm |
| Control | 6,425 | 24 | 105 | 25 | -95 dBm |

The same BLE address may be counted in several phases. A distinct address does **not** imply a distinct physical device.

## 5. Candidate Find My advertisement

A single observed random-type address, `f1:23:fa:cf:0f:87`, produced **157** reports with the 31-byte payload prefix `1E FF 4C 00 12 19`. Here `4C 00` is Apple's BLE company identifier, and `12 19` matches the historical Find My advertisement format described by Adam Catley and in the nRootTag research. The observed status byte after the prefix was `10`.

This address is our **strongest AirTag candidate**, because its median RSSI changed substantially when we introduced our tag near the scanner:

- Baseline: **18 reports; median −95 dBm**.
- Target present: **114 reports; median −66 dBm**.
- Control: **25 reports; median −95 dBm**.

The median target-present signal was **29 dB stronger** than either other phase. This controlled change supports—but does not independently prove—the assignment of this radio source to our AirTag.

**Important anomaly:** the same Find My-format address was still detected at approximately −95 dBm during both nominally 'absent' phases. Thus our removal did not completely eliminate the radio source from reception, or else it was not our AirTag. The signal also began becoming weak around **6:50–7:20 elapsed**, before the noted **7:47** removal boundary. Possible explanations include earlier movement/obstruction, differences between timer and physical events, or an unrelated transmitter. A repeat with reliable event annotations and better radio isolation is needed.

## 6. Payload and identifier stability

For the Find My-format candidate, we observed **one BLE address** and **two raw payload variants** over this 10-minute recording. The variants differed only in the **last byte** (`AB` versus `DF`); the first was last observed at **8:41.452** elapsed and the second first observed at **8:49.299** elapsed. The actual change happened somewhere between those sightings, not necessarily at the second timestamp.

**No address rotation was observed for this candidate in E0.** We cannot infer its rotation period or claim successful linking across different addresses. A common vendor prefix identifies a message format, not an individual AirTag.

## 7. Interpretation and limitations

We have validated an operational ESP32-S3 + Python scanning/logging pipeline and have identified a strong Find My-format candidate with a substantial phase-associated RSSI change. The experiment supports a preliminary claim that our receiver can observe Find My-format BLE data without pairing.

We have **not** yet established the physical device identity beyond reasonable doubt, confirmed that the tag was truly out of radio range during baseline/control, detected a BLE address rotation, measured AirTag-specific rotation timing, shown recognition after rotation, or evaluated the security of Apple's cloud reports or unwanted-tracker alerts.

## 8. Next actions

1. Repeat E0 with the device more effectively isolated in the absent phases; record the **actual wall-clock times** of introduction/removal, and keep the owner-phone condition fixed.
2. Retain the full raw CSV locally. Save this Markdown file and the accompanying RSSI plot in the repository under `experiments/E0/`.
3. Start E1 only after we can consistently attribute the Find My-format packet to our group-owned AirTag. For E1, use extended recordings spanning potential identifier changes rather than inferring rotation from a 10-minute test.

## 9. Sources and provenance

- Data: group capture `E0_01.csv`, 11 November 2026; manually recorded phase times provided by the group.
- Scanner and analysis implementation: project repository, `experiments/E0/BLE_Linkability_Scanner.ino` and `ble_serial_logger.py`.
- Apple Find My payload reference: Adam Catley, *Apple AirTag Reverse Engineering*, https://adamcatley.com/AirTag.
- Additional Find My advertisement format: Chen et al., *Tracking You from a Thousand Miles Away! Turning a Bluetooth Device into an Apple AirTag Without Root Privileges*, USENIX Security 2025, Table 1, https://www.usenix.org/system/files/usenixsecurity25-chen-junming.pdf.

**Companion evidence:** `E0_phase_summary.csv`, `E0_apple_advertisement_summary.csv`, `E0_findmy_candidate_rssi.png`.

### Owner-device proximity

During the E0 experiment, the AirTag was separated from its owner's iPhone, which was located in another city. The owner device was therefore outside Bluetooth communication range throughout the recording.

The experiment was conducted using an unpaired ESP32-S3 acting as a passive BLE observer. No connection or pairing attempt was made with the AirTag.

This condition remained constant during the baseline, target-present, and control phases. The AirTag's exact internal operating state was not independently verified.
