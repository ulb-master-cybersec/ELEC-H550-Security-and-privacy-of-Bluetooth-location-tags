cd ~/Downloads/ble_linkability_esp32s3

source .venv/bin/activate

python -m serial.tools.list_ports -v

python ble_serial_logger.py \
  --port /dev/ttyACM0 \
  --session E0_01 \
  --output raw/E0_01.csv

# Press Ctrl+C after the recording

python ble_summarize.py raw/E0_01.csv

sha256sum raw/E0_01.csv
