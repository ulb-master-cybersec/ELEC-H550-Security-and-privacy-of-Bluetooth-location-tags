# E1 — Results: BLE Identifier and Advertising Payload Rotation

**Course:** ELEC-H550 — Security and Privacy of Bluetooth Location Tags  
**Capture dates:** 11, 13 and 14 November 2026  
**Sessions:** `E1_01`, `E1_02`, `E1_03`, `E1_04`  
**Receiver:** ESP32-S3 running our passive BLE scanning firmware  
**Raw evidence:** [`experiments/E1/raw/`](https://github.com/ulb-master-cybersec/ELEC-H550-Security-and-privacy-of-Bluetooth-location-tags/tree/da194141ceedbe386a28eb948e999bccb47e3b4b/experiments/E1/raw)

## 1. Objective

Following the scanner validation in E0, we investigated the temporal stability of the Bluetooth identifiers and advertising payload of our group-owned Apple AirTag. Our objectives were to determine whether an unpaired passive BLE observer could:

- Recognize the AirTag during a recording using its observed BLE address and advertising payload.
- Observe changes in the advertising payload and estimate the interval between these changes.
- Detect different BLE identifiers across recording sessions.
- Identify which conclusions about reidentification across address rotations are supported by our measurements.

We distinguish short-term linkability under a stable identifier from reidentification after an identifier rotation. We do not attempt to retrieve location reports from Apple's Find My servers or reproduce active attacks.

## 2. Setup and methodology

We used the ESP32-S3 and Python logging pipeline developed for E0. The firmware requests passive BLE scanning with a nominal scan interval of 100 ms, a scan window of 80 ms and duplicate filtering disabled. We did not initiate BLE connections, pairing or active scan requests.

The intended E1 setup was a stationary AirTag approximately 1 m from the scanner. The AirTag was separated from its owner's iPhone, which was located in another city. Distance, orientation and owner-device separation are experimental conditions reported by the group, not values independently measured by the CSV logger. The tag's internal operating state and firmware version were not independently verified.

For the analysis, we processed all rows of the four committed CSV files, using host UTC timestamps rather than assuming that the ESP32 clock was synchronized between sessions. All times in this document are **UTC** (Belgian local time was UTC+1 on these dates). Capture duration is the difference between the first and last recorded host timestamps, not the exact time the scanner was powered on.

We selected records whose hexadecimal advertising payload starts with `1E FF 4C 00 12 19`, matching the Find My-format candidate used in E0. This is a format-level filter, not an AirTag serial-number filter. We grouped these records by observed address and compared report counts, duration of visibility, RSSI and complete payload values. We used the controlled setup, the E0 candidate, and the persistent relatively strong signal to identify the most likely target in each session. We then ordered its reports by acquisition time and counted transitions between consecutive distinct payload values.

## 3. Dataset and capture quality

| Session | Date (2026) | First report (UTC) | Last report (UTC) | Recorded span | Total BLE reports | Distinct observed addresses |
|---|---|---|---|---:|---:|---:|
| E1_01 | 11 Nov | 16:34:09.835 | 17:04:18.574 | 30 min 08.739 s | 128,983 | 72 |
| E1_02 | 11 Nov | 17:05:41.613 | 18:00:07.287 | 54 min 25.674 s | 258,357 | 118 |
| E1_03 | 13 Nov | 18:30:40.980 | 19:23:52.465 | 53 min 11.485 s | 227,746 | 133 |
| E1_04 | 14 Nov | 09:20:37.967 | 10:15:39.052 | 55 min 01.085 s | 216,385 | 171 |
| **Total** | **3 days** | — | — | **3 h 12 min 46.983 s** | **831,471** | — |

These are the actual recorded durations; the three longer sessions were approximately 53–55 minutes rather than the originally planned 60–90 minutes. The four recordings are not continuous across days. Distinct address counts are per session and cannot be added to obtain a physical device count.

All 831,471 data rows had the expected 11 comma-separated fields. Each file contained its corresponding session ID, and no decreases in the host monotonic timestamp were detected in file order. These checks do not establish that every over-the-air advertisement was received or that every field is correct.

We identified 5,047 Find My-format reports in total, including 4,206 reports associated with our principal target candidates and 841 reports associated with other observed addresses.

## 4. Target candidate identification

| Session | Principal candidate address | Candidate reports | All Find My-format reports | Median candidate RSSI | RSSI range | Median inter-report gap | Maximum inter-report gap |
|---|---|---:|---:|---:|---|---:|---:|
| E1_01 | `f1:23:fa:cf:0f:87` | 659 | 659 | -60 dBm | -84 to -51 dBm | 2.007 s | 10.015 s |
| E1_02 | `f1:23:fa:cf:0f:87` | 1,177 | 1,177 | -60 dBm | -83 to -51 dBm | 2.006 s | 10.017 s |
| E1_03 | `c8:96:ae:b4:bd:b7` | 1,151 | 1,819 | -61 dBm | -83 to -55 dBm | 2.007 s | 10.019 s |
| E1_04 | `fb:c0:1b:1e:b9:06` | 1,219 | 1,392 | -62 dBm | -83 to -52 dBm | 2.006 s | 10.024 s |
| **Total** | **3 distinct candidates** | **4,206** | **5,047** | — | — | — | — |

The first two sessions contained the same Find My-format address identified during E0. Each principal candidate was observed within approximately two seconds of both the start and end of its respective recording, and the median signal strength remained between -60 and -62 dBm.

In E1_03, four additional Find My-format addresses were observed (668 reports in total). Their median RSSIs were -95, -82, -82 and -81.5 dBm. In E1_04, three additional addresses were observed (173 reports in total), with medians of -88, -82 and -91 dBm. None was observed throughout its entire session. We exclude these additional sources from the target analysis and do not assign them to particular physical devices.

The persistence and consistently stronger signal of the principal candidate in each session support the attribution to our nearby AirTag. All three principal candidates also had the same observed status byte, `10`, following the common Find My-format prefix. Nevertheless, neither RSSI nor a shared status byte independently authenticates a physical tag. Our across-session attribution therefore relies on the controlled experimental context, not on a demonstrated attacker-side reidentification algorithm.

The principal candidates were recorded with address type `1` (random in our scanner's address-type representation). No principal candidate address changed within an individual recording. Candidate observations were intermittent, with median inter-report gaps of approximately 2 s and maximum observed gaps of approximately 10 s; these are receiver-side observation intervals and should not be interpreted as the exact radio advertising interval.

## 5. Advertising payload changes

### 5.1. Stable and changing fields

All principal candidate payload variants were 31 bytes long. Within each session, the first 30 bytes remained identical and only the last byte (offset 30, zero-indexed) changed.

The following table shows an observed payload from each session. The final byte is separated for readability.

| Session | Stable first 30 bytes (hex) | Example final byte |
|---|---|---|
| E1_01 | `1EFF4C0012191076013BA5429B4C6FAB071EBC8E5F584ED8D7D773D58803` | `A1` |
| E1_02 | `1EFF4C0012191076013BA5429B4C6FAB071EBC8E5F584ED8D7D773D58803` | `6D` |
| E1_03 | `1EFF4C001219102F699E60E673FD1C5165430D25124CEEAFF9B0AF075200` | `B1` |
| E1_04 | `1EFF4C0012191039450C852E5082F0C959224C6D32D2823467ADB9E86102` | `D7` |

The common first six bytes describe the observed advertising format: an AD structure of length `1E`, manufacturer-specific type `FF`, Apple company identifier `4C 00`, and the `12 19` Find My-format type/length combination. Byte offset 6 (`10`) is the observed status byte. The interpretation of the remaining fields as key-related information and the last-byte behavior follows the technical literature cited in E0; we have not independently validated the cryptographic meaning of each byte.

| Session | Distinct complete payloads | Consecutive payload transitions | Final-byte sequence in acquisition order |
|---|---:|---:|---|
| E1_01 | 3 | 2 | `A1` → `46` → `6D` |
| E1_02 | 5 | 4 | `6D` → `C8` → `84` → `21` → `A4` |
| E1_03 | 4 | 3 | `B1` → `F3` → `55` → `45` |
| E1_04 | 4 | 4 | `D7` → `36` → `D7` → `7C` → `E1` |
| **Total** | **15 globally distinct payloads** | **13** | — |

The payload ending in `6D` is identical in E1_01 and E1_02. In E1_04, `D7` reappeared after `36`, so five successive payload states correspond to only four distinct payload values. This demonstrates why counting distinct values does not necessarily count the number of transitions. We do not assume the last byte is unique, monotonic or a reliable device identifier.

### 5.2. Transition timing

For each transition, the last report with the preceding value and first report with the new value bound the observed change. The exact change time is not known because advertisements are received intermittently.

| Session | Change | Last observation of old value (UTC) | First observation of new value (UTC) |
|---|---|---|---|
| E1_01 | `A1` → `46` | 16:44:55.802 | 16:44:59.643 |
| E1_01 | `46` → `6D` | 16:59:55.849 | 16:59:59.626 |
| E1_02 | `6D` → `C8` | 17:14:53.678 | 17:14:57.593 |
| E1_02 | `C8` → `84` | 17:29:55.797 | 17:29:57.565 |
| E1_02 | `84` → `21` | 17:44:55.728 | 17:45:03.562 |
| E1_02 | `21` → `A4` | 17:59:53.724 | 17:59:59.525 |
| E1_03 | `B1` → `F3` | 18:44:46.930 | 18:44:50.662 |
| E1_03 | `F3` → `55` | 18:59:48.869 | 18:59:50.644 |
| E1_03 | `55` → `45` | 19:14:48.702 | 19:14:52.631 |
| E1_04 | `D7` → `36` | 09:29:44.475 | 09:29:48.422 |
| E1_04 | `36` → `D7` | 09:44:46.526 | 09:44:48.402 |
| E1_04 | `D7` → `7C` | 09:59:46.581 | 09:59:50.392 |
| E1_04 | `7C` → `E1` | 10:14:44.535 | 10:14:48.371 |

The nine intervals between successive first observations of a new value **within the same session** ranged from 895.963 to 905.997 seconds, with a median of 899.982 seconds (approximately 15 minutes). We excluded intervals spanning recording gaps from this calculation.

This is consistent with the approximately 15-minute final-byte changes described in the historical AirTag technical reference used for E0. It does not demonstrate a 15-minute BLE address rotation: the address and first 30 payload bytes remained stable during these transitions.

## 6. Address changes across sessions

The principal candidate address and the first 30 bytes of its payload were identical in both recordings on 11 November. Different addresses and payload bodies were observed on 13 and 14 November:

| Recording date | Principal observed address | Result |
|---|---|---|
| 11 November | `f1:23:fa:cf:0f:87` | Same candidate as E0; stable in E1_01 and E1_02 |
| 13 November | `c8:96:ae:b4:bd:b7` | Different candidate address and payload body |
| 14 November | `fb:c0:1b:1e:b9:06` | Different candidate address and payload body again |

Between the three different-address payload bodies, the first seven bytes (format and observed status) were identical, while every byte at offsets 7–29 differed in each pairwise comparison. Consequently, we did not observe an unchanged identifier-like payload byte in this region across the three principal addresses. An unchanged common prefix/status is not sufficient to distinguish our AirTag from another tag with the same format and status.

The last observation of the 11 November candidate and the first observation of the 13 November candidate were separated by 48 h 30 min 37.260 s. The corresponding gap between 13 and 14 November was 13 h 56 min 47.265 s. We have no continuous measurements of the target during these gaps. Under our controlled attribution, the observations support at least one identifier change in each gap, but do not establish the number or precise times of rotations or prove a 24-hour rotation schedule. We did not directly observe a principal address transition or independently link the old and new addresses using BLE data alone.

## 7. Interpretation in relation to our research questions

| Research question | Experimental observation | Supported conclusion |
|---|---|---|
| What information can an unauthorized observer obtain? | Address, address type, manufacturer advertising data, received signal strength and timestamps are visible to the passive scanner. | A receiver can collect these observable fields without pairing or accessing the owner's account. |
| Under which conditions can a tag be recognized over time? | The same principal address and first 30 payload bytes remained stable during each recording despite approximately 15-minute changes to the last byte. | Short-term recognition under a stable identifier was possible in our controlled setup, including over a recording of approximately 55 minutes. |
| What happens across address changes? | Different principal addresses and substantially different payload bodies were observed across days. | The observations are consistent with identifier rotation reducing straightforward address-based tracking. We have not demonstrated reidentification across rotations from BLE data alone. |
| Do privacy protections prevent unauthorized tracking completely? | We observed stable identifiers during individual captures, but no continuous address transition. | E1 shows a short-term linkability window, not a general defeat of Find My privacy protections or access to remote location data. |

## 8. Limitations

- We used one known AirTag. The principal candidate assignment is supported by experimental context, persistence and RSSI, but no independent identity ground truth is present in each record. We cannot estimate reidentification accuracy or false-positive rates for several genuine AirTags.
- The four recordings cover about 3 h 13 min of actual recorded time across three dates, not a continuous multiday or 24-hour trace. We cannot derive the address/public-key rotation period or synchronization of address and payload changes.
- We used an exact Find My-format prefix to select candidates. Alternative formats or modes are not evaluated, and the prefix can also occur in advertisements of other compatible devices.
- The iPhone was outside Bluetooth range; behavior near the owner's phone may differ. Firmware and internal state were not independently confirmed.
- ESP32 scanning reports are not loss-free radio-level packet captures. RSSI is affected by propagation, orientation and interference; observation gaps do not necessarily indicate transmitter inactivity. Host timestamps include scanning and serial logging latency.
- Other devices were visible in the recordings. We do not interpret their identities, and their full addresses/payloads are omitted from this analysis. The raw captures contain bystander data and should remain access-restricted.

## 9. Conclusion and next steps

E1 provides stronger evidence of short-term BLE linkability than E0. In four passive recording sessions, we identified a persistent, strongly received Find My-format candidate associated with our AirTag under controlled conditions. Its last advertising byte changed 13 times in total, with observed intervals close to 15 minutes, while its address and first 30 payload bytes remained stable within each recording. Three different principal addresses were observed across recording dates, with the identifier-like part of the payload changing as well.

Our results therefore support temporary tracking by a nearby passive observer **while an identifier remains stable**. They do not demonstrate tracking of the same physical AirTag after a full identifier rotation using BLE observations alone.

To evaluate reidentification across rotations in E2, a continuous recording spanning an expected identifier change (for example, an extended 26-hour capture if feasible) would be useful. Ideally, we would include a second group-controlled AirTag and independent ground truth to distinguish genuine associations from coincidental signal or format similarities. E3 can then investigate reception conditions and missing observations using our available ESP32-S3 receivers. These are proposed next measurements, not completed results.

## 10. Sources and reproducibility

We analyzed the complete contents of the four raw Git blobs on the `brice/experimentation` branch, pinned to commit [`da194141ceedbe386a28eb948e999bccb47e3b4b`](https://github.com/ulb-master-cybersec/ELEC-H550-Security-and-privacy-of-Bluetooth-location-tags/tree/da194141ceedbe386a28eb948e999bccb47e3b4b). The following identifiers are Git blob SHAs, not SHA-256 checksums of the CSV files.

| File (relative to `experiments/E1/raw/`) | Size (bytes) | Git blob SHA |
|---|---:|---|
| `E1_01.csv` | 20,766,006 | `64d8385f23a2d3bc7ab6274a796821af5e3237a5` |
| `E1_02.csv` | 41,886,864 | `159b45cdddf1480e64db73be9f58c11effecfcf1` |
| `E1_03.csv` | 36,638,143 | `d9406ba5c2ddc95d6127b4caa4040163ab1074cd` |
| `E1_04.csv` | 34,297,487 | `37e1f43acc3887dd155fa16e47abafce9599f1db` |

The analysis procedure is reproducible by filtering `payload_hex` on the prefix `1EFF4C001219`, grouping by `address_observed`, computing descriptive statistics on `rssi_dbm` and `timestamp_utc` for each address, and comparing consecutive full payload strings in file order. Repeated payload values are retained when they reappear after an intervening value. Per-session time spans include all BLE records; candidate inter-report statistics use only the principal candidate's matching reports.

- [E0 results and candidate identification](https://github.com/ulb-master-cybersec/ELEC-H550-Security-and-privacy-of-Bluetooth-location-tags/blob/da194141ceedbe386a28eb948e999bccb47e3b4b/experiments/E0/E0_results.md).
- Scanner and logger: `experiments/E1/BLE_Linkability_Scanner.ino`, `ble_serial_logger.py`.
- Adam Catley, *Apple AirTag Reverse Engineering*, https://adamcatley.com/AirTag (technical reference already used in E0).
- Chen et al., *Tracking You from a Thousand Miles Away! Turning a Bluetooth Device into an Apple AirTag Without Root Privileges*, USENIX Security 2025, Table 1 (advertising format reference already used in E0).

The numerical findings in this document are derived from our E1 recordings; literature references provide interpretation of the advertising format and historical rotation behavior, not additional measurements of our tag.
