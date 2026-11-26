/*
 * ESP32-S3 BLE advertisement logger for authorized laboratory measurements.
 * Arduino-ESP32 board package + NimBLE-Arduino 2.x (API checked against 2.5.1).
 * IMPORTANT: passive scan only. No GATT connections, pairing, or scan requests.
 * Output: ADV,device_ms,address,address_type,rssi,adv_type,adv_length,payload_hex
 * This is a HOST/controller advertisement report, not a full PHY packet capture.
 */
#include <Arduino.h>
#include <NimBLEDevice.h>

class BLELoggerCallbacks : public NimBLEScanCallbacks {
  void onResult(const NimBLEAdvertisedDevice* dev) override {
    // millis() is the ESP-side report callback time, not the on-air timestamp.
    const auto& bytes = dev->getPayload();
    const std::string address = dev->getAddress().toString();
    Serial.printf("ADV,%lu,%s,%u,%d,%u,%u,",
                  static_cast<unsigned long>(millis()),
                  address.c_str(),
                  static_cast<unsigned>(dev->getAddressType()),
                  static_cast<int>(dev->getRSSI()),
                  static_cast<unsigned>(dev->getAdvType()),
                  static_cast<unsigned>(dev->getAdvLength()));
    for (uint8_t b : bytes) {
      Serial.printf("%02X", b);
    }
    Serial.println();
  }
};

BLELoggerCallbacks logger;

void setup() {
  Serial.begin(115200);
  delay(1500);
  NimBLEDevice::init("");
  NimBLEScan* scan = NimBLEDevice::getScan();
  scan->setActiveScan(false);        // passive: no scan requests
  scan->setScanCallbacks(&logger, true); // report repeated advertisements
  scan->setDuplicateFilter(0);      // no controller duplicate filtering requested
  scan->setInterval(100);           // ms
  scan->setWindow(80);              // ms, 80% requested duty cycle
  scan->setMaxResults(0);           // callback streaming; do not cache results
  Serial.println("# Passive BLE scan; interval_ms=100; window_ms=80; duplicates=enabled");
  if (!scan->start(0, false, true)) {  // 0 = scan indefinitely in NimBLE-Arduino 2.x
    Serial.println("# ERROR: BLE scan could not start");
  }
}

void loop() {
  delay(1000);
}
