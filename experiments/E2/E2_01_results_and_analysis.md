# E2 — Observing an AirTag address transition

*ELEC-H550 · Session E2_01 · 24–25 November 2026*

In a continuous BLE recording lasting **24 h 04 min 51 s**, we observed two dominant Find My address sequences separated by **1.85 s**. All six address bytes and all payload bytes at offsets 7–29 changed at this transition. The timing, received signal strength and controlled setup support our attribution of both sequences to the same AirTag. That attribution depends on the experimental context. The fields retained across the transition describe the message format and device status without identifying an individual tag.

## Experimental setup and method

We used the same group-owned AirTag as in our previous experiments. We kept it stationary approximately one metre in front of our passive BLE scanner, with the owner’s phone outside Bluetooth range throughout. We did not move the tag or interrupt the capture. We did not independently verify the tag’s firmware version or internal operating state.

We processed all **4,951,884** reports in `E2_01.csv`. We selected manufacturer-specific advertising data matching the long Find My format used in E1, grouped the matching reports by observed BLE address and examined the two most frequent addresses. We label them **A** and **B**. A format match identifies a type of advertisement. Attribution to our AirTag comes from the controlled setup and the evidence around the transition. We use UTC timestamps to report when observations occurred and the host’s monotonic clock to calculate intervals.

| Capture metric | Result |
|---|---:|
| First recorded report (UTC) | 24 November, 08:39:16.706 |
| Last recorded report (UTC) | 25 November, 08:44:07.771 |
| Capture span | 24 h 04 min 51.065 s |
| Reports matching the long Find My format | 35,927 across 18 observed addresses |
| Reports under A and B | 32,591 (90.7% of matching reports) |
| Longest interval between consecutive logged BLE reports, across all addresses | 0.270 s |

We found 35 malformed address fields, three mismatches between the declared and recorded payload lengths, and eight isolated decreases in the scanner’s `device_ms` counter. Neither host timestamp field moved backwards. The records under A and B had well-formed addresses and consistent payload lengths. The intervals in the capture describe what the receiver logged. Individual transmissions may have been missed.

## Results

| Observed address | Reports | First reception (UTC) | Last reception (UTC) | Observed span | Median RSSI over the full sequence |
|---|---:|---|---|---|---:|
| A | 24,509 | 24 Nov., 08:39:16.906 | 25 Nov., 02:59:23.655 | 18 h 20 min 06.749 s | −68 dBm |
| B | 8,082 | 25 Nov., 02:59:25.503 | 25 Nov., 08:44:03.105 | 5 h 44 min 37.602 s | −59 dBm |

The last report under A was followed **1.847 s** later by the first report under B. The observed sequences did not overlap. The gap was comparable to the typical interval between reports within each sequence, which had a median of about **2.01 s**. Within the minute before the last A report and the minute after the first B report, the median RSSI was **−64 dBm** on both sides, based on **23 and 22 reports**, respectively. We recorded no other address using the long Find My format in the five minutes before or after the final A report. These timings bound the observations at our receiver. The exact instant of the change on air remains unknown.

| Field | Within A and within B | Across the transition |
|---|---|---|
| Observed BLE address | Stable within each sequence | All six bytes changed |
| Payload offsets 0–6 | Stable | The format prefix and status byte remained identical |
| Payload offsets 7–29 | Stable within each sequence | All 23 bytes changed |
| Payload offset 30 (final byte) | Changed repeatedly at a stable address | The observed value changed |

We counted **94 observed changes of the final byte** at a stable address: 72 under A and 22 under B. The median of the **92 intervals between consecutive changes within the same sequence** was **899.973 s**, approximately 15 minutes. One interval was close to 30 minutes. The capture cannot distinguish a repeated value from a missed change or another cause for that interval. The observed quarter-hour pattern applies to the final byte. We observed only one change of address, so its rotation period remains undetermined. A was already visible at the start of the capture, and B was visible near its end, leaving their full lifetimes unknown.

## Analysis and implications

**E2 narrows the gap left by E1.** In E1, we observed different candidate addresses in separate recordings and could only place a possible rotation somewhere between sessions. In E2, the gap between the two candidate addresses was comparable to the usual time between received reports. The stationary setup, matched local RSSI medians and absence of other long-format candidates around the transition make a rotation of our AirTag a plausible explanation for the successive observations. The full-sequence RSSI medians differed by 9 dB even though the tag remained stationary. We therefore use RSSI as supporting evidence around the transition and avoid interpreting it as a measure of distance or device identity.

**The two types of change have different consequences for linkability.** When the final byte changed at roughly 15-minute intervals, the address and the first 30 payload bytes stayed stable within each sequence. Those stable fields allowed repeated observations to be grouped over time. At the A-to-B transition, the first report under B already carried a different value in the region that had remained stable under A. The shared format and status fields provide no device-specific evidence for pairing the two addresses. A nearby observer could notice their close succession, but our single-tag experiment cannot establish how reliable such an association would be among multiple tags.

For our research questions, **E2 documents which fields remained observable and stable within an address sequence and what changed at one likely rotation**. It gives us evidence of temporary local linkability and shows where direct matching by address or a stable device-specific payload value stops working in this trace. We cannot infer a universal rotation schedule, measure reidentification accuracy across multiple AirTags or assess the effectiveness of unwanted-tracking alerts from this capture.

## Data provenance

The source archive `E2_01.zip` contains `E2_01.csv` (799,447,129 bytes). We processed the complete CSV from the archive.

- ZIP SHA-256 `675c6ed02acde0bc0816e6f2d732c615ce946611cae45ff08367e4199977f63a`
- CSV SHA-256 `66e052c717a3c722881eca653751d0882f91d8bfe76ac861bc87945499aabfad`
