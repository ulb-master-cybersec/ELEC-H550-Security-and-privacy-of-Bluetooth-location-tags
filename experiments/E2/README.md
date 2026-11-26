# E2 — AirTag address transition

We recorded passive BLE scan reports from a stationary, group-owned AirTag placed approximately one metre in front of the scanner. The owner’s phone remained outside Bluetooth range. Our [results and analysis](E2_01_results_and_analysis.md) describe the observed transition and the evidence used to associate the two address sequences with our tag.

## Reproduce the analysis

Run these commands from the root of the repository with Python 3. The script reads the existing archive directly and prints a JSON summary with anonymised address labels A and B.

```bash
python3 experiments/E2/analyze_e2.py experiments/E2/raw/E2_01.zip
```

The script also accepts the extracted `E2_01.csv`. It checks the CSV checksum against the capture used for the published E2_01 results. The expected summary includes 4,951,884 logged reports, a 1.847 s interval between the final report under A and the first report under B, and 94 observed final-byte changes across the two address sequences.

We count 35,927 reports matching the Find My format across 18 distinct address field values. After excluding malformed addresses and payload-length mismatches, 35,924 qualifying reports across 16 valid addresses remain. The reported results for A and B are identical before and after these exclusions.

## Regenerate the figure

The figure compares one observed final-byte change within address A with the transition between A and B. Each square represents one byte. Colour indicates whether that byte differs between the two reports being compared.

![Byte changes within a BLE address and at the A-to-B transition](E2_01_byte_changes.png)

With Matplotlib installed in the Python environment, run:

```bash
python3 experiments/E2/analyze_e2.py experiments/E2/raw/E2_01.zip \
  --figure experiments/E2/E2_01_byte_changes.png
```

## Record a new session

Flash `BLE_Linkability_Scanner.ino` to the ESP32-S3 and install `pyserial` in the Python environment. Run the logger from the root of the repository. Use the port reported by the first command and choose a fresh session ID and output filename.

```bash
python3 -m serial.tools.list_ports -v
python3 experiments/E2/ble_serial_logger.py \
  --port /dev/ttyACM0 \
  --session E2_02 \
  --output experiments/E2/raw/E2_02.csv
```

Use Ctrl+C to finish. The existing `ble_summarize.py` provides a general summary for a newly recorded CSV. `analyze_e2.py` reproduces the analysis of the original E2_01 capture.
