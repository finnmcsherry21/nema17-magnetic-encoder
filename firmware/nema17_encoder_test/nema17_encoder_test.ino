// NEMA 17 rear magnetic encoder (AS5600) test
// Wiring (3.3 V): VCC->3V3, GND->GND, SDA->GPIO21, SCL->GPIO22 on ESP32 DevKit V1.
// Works on Arduino Uno too (A4 = SDA, A5 = SCL); use 5 V only if SJ_3V3 is cut open.
// Serial Monitor: 115200 baud.

#include <Wire.h>

static const uint8_t AS5600_ADDR = 0x36;

#if defined(ESP32)
static const int PIN_SDA = 21;
static const int PIN_SCL = 22;
#endif

uint8_t readReg8(uint8_t reg) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return 0xFF;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)1) != 1) return 0xFF;
  return Wire.read();
}

uint16_t readReg12(uint8_t reg) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return 0xFFFF;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)2) != 2) return 0xFFFF;
  uint16_t hi = Wire.read();
  uint16_t lo = Wire.read();
  return ((hi & 0x0F) << 8) | lo;
}

void setup() {
  Serial.begin(115200);
  delay(300);
#if defined(ESP32)
  Wire.begin(PIN_SDA, PIN_SCL);
#else
  Wire.begin();
#endif
  Wire.setClock(400000);

  Wire.beginTransmission(AS5600_ADDR);
  if (Wire.endTransmission() != 0) {
    Serial.println("AS5600 not found at 0x36. Check VCC, GND, SDA, SCL.");
  } else {
    Serial.println("AS5600 found at 0x36.");
  }
  Serial.println("raw_angle,degrees,agc,magnitude,magnet");
}

void loop() {
  uint8_t status = readReg8(0x0B);      // MD bit5, ML bit4, MH bit3
  uint16_t raw = readReg12(0x0C);       // RAW ANGLE
  uint8_t agc = readReg8(0x1A);         // AGC
  uint16_t mag = readReg12(0x1B);       // MAGNITUDE

  bool md = status & 0x20;  // magnet detected
  bool ml = status & 0x10;  // magnet too weak
  bool mh = status & 0x08;  // magnet too strong

  float deg = raw * 360.0f / 4096.0f;

  Serial.print(raw);
  Serial.print(',');
  Serial.print(deg, 2);
  Serial.print(',');
  Serial.print(agc);
  Serial.print(',');
  Serial.print(mag);
  Serial.print(',');
  if (!md) Serial.println("NO MAGNET");
  else if (ml) Serial.println("TOO WEAK - move magnet closer");
  else if (mh) Serial.println("TOO STRONG - move magnet farther");
  else Serial.println("OK");

  delay(100);
}
