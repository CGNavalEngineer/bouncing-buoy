// bbd2_bench.ino - BBD2 servo bench test: Adafruit QT Py ESP32-S3 + up to 6 x TowerPro MG92B
// Work Claude, 2026-11-04. Repo: CGNavalEngineer/bouncing-buoy (main). Arduino needs this file
// in a folder called bbd2_bench/.
//
// What it checks before anything is printed or assembled:
//   1. the six QT Py pins drive servos (Arduino pin names, not GPIO numbers)
//   2. pulse range: which pulse widths give centre and +/-45 / +/-90 deg on a real MG92B
//   3. direction: which way each servo turns for a longer pulse (mirrored legs must flip)
//   4. power: all six moving together without the QT Py browning out or resetting
//
// Needs: Arduino IDE, board package "esp32" by Espressif (board: Adafruit QT Py ESP32-S3
// No PSRAM), library "ESP32Servo" by Kevin Harrington (Library Manager).
//
// Wiring (bench, servos loose on the table, horns on, nothing attached to the horns):
//   5 V 10 A supply -> perfboard +5 V and GND rails, 2200 uF + 1000 uF across the rails.
//   Servo n: brown -> GND rail, red -> +5 V rail, orange -> QT Py pin below.
//   QT Py GND -> GND rail (shared ground is required).
//   QT Py powered from the laptop over USB-C. Do NOT connect the +5 V rail to the QT Py.
//
//   servo 1  A0   leg az  70  side +1
//   servo 2  A1   leg az 110  side -1 (mirrored)
//   servo 3  A2   leg az 190  side +1
//   servo 4  A3   leg az 230  side -1 (mirrored)
//   servo 5  TX   leg az 310  side +1
//   servo 6  RX   leg az 350  side -1 (mirrored)
//   (leg order and sides match bbd2_assembly.json; keep this mapping for the real firmware)
//
// Safety: nothing moves at power-up. Servos only get pulses after you attach them. The MG92B has
// no mechanical end stops, so the sketch clamps every pulse to 500..2500 us; widen the sweep
// limits a little at a time and stop if a servo buzzes or strains at either end.
//
// Use: Serial Monitor at 115200 baud, line ending "Newline". Type ? for the command list.

#include <ESP32Servo.h>
#include "esp_system.h"

const int NS = 6;
const int PINS[NS] = {A0, A1, A2, A3, TX, RX};
const char *PIN_NAMES[NS] = {"A0", "A1", "A2", "A3", "TX", "RX"};
const int AZ[NS] = {70, 110, 190, 230, 310, 350};
const int SIDE[NS] = {+1, -1, +1, -1, +1, -1};

const int US_CLAMP_LO = 500, US_CLAMP_HI = 2500, US_CENTRE = 1500;

Servo sv[NS];
bool attached_[NS] = {false};
int us_[NS];
int sel = 0;                       // 0 = all attached servos, 1..6 = one servo
int sweepLo = 1000, sweepHi = 2000;

enum Mode { IDLE, SWEEP, LOADTEST };
Mode mode = IDLE;
int sweepPos = US_CENTRE, sweepDir = +1;
unsigned long lastStep = 0;
int loadCycle = 0;
unsigned long loadT0 = 0;

void status();

int clampUs(int v) { return v < US_CLAMP_LO ? US_CLAMP_LO : (v > US_CLAMP_HI ? US_CLAMP_HI : v); }

void attachOne(int i) {
  if (attached_[i]) return;
  us_[i] = US_CENTRE;
  sv[i].setPeriodHertz(50);
  sv[i].attach(PINS[i], US_CLAMP_LO, US_CLAMP_HI);
  sv[i].writeMicroseconds(us_[i]);
  attached_[i] = true;
  Serial.printf("  servo %d on %s attached at %d us\n", i + 1, PIN_NAMES[i], us_[i]);
}

void detachAll() {
  for (int i = 0; i < NS; i++) {
    if (attached_[i]) sv[i].detach();
    attached_[i] = false;
  }
  mode = IDLE;
  Serial.println("  all servos off (no pulses, servos go limp)");
}

// apply a pulse to the selection (one servo, or every attached servo)
void setSel(int v) {
  v = clampUs(v);
  for (int i = 0; i < NS; i++) {
    if (!attached_[i]) continue;
    if (sel != 0 && i != sel - 1) continue;
    us_[i] = v;
    sv[i].writeMicroseconds(v);
  }
}

void nudgeSel(int d) {
  for (int i = 0; i < NS; i++) {
    if (!attached_[i]) continue;
    if (sel != 0 && i != sel - 1) continue;
    us_[i] = clampUs(us_[i] + d);
    sv[i].writeMicroseconds(us_[i]);
  }
  status();
}

bool anyAttached() {
  for (int i = 0; i < NS; i++) if (attached_[i]) return true;
  return false;
}

void status() {
  Serial.printf("  selected: %s | sweep %d..%d us | mode %s\n", sel == 0 ? "all" : String(sel).c_str(),
                sweepLo, sweepHi, mode == IDLE ? "idle" : (mode == SWEEP ? "sweep" : "load test"));
  for (int i = 0; i < NS; i++) {
    Serial.printf("  servo %d  %-2s  az %3d  side %+d  %s", i + 1, PIN_NAMES[i], AZ[i], SIDE[i],
                  attached_[i] ? "ON " : "off");
    if (attached_[i]) Serial.printf("  %4d us", us_[i]);
    Serial.println();
  }
}

void help() {
  Serial.println(F(
    "\nBBD2 servo bench test - commands (then Enter):\n"
    "  ?          this list\n"
    "  i          status\n"
    "  s N        select servo N (1-6) and attach it at 1500 us; s 0 = all attached servos\n"
    "  a          attach all six at 1500 us (centre)\n"
    "  c          selection to centre (1500 us)\n"
    "  p US       selection to US microseconds (clamped 500..2500), e.g. p 1700\n"
    "  + / -      selection +/-10 us        ++ / --   +/-100 us\n"
    "  l US       sweep low limit           h US      sweep high limit\n"
    "  w          sweep the selection slowly between the limits (any command stops it)\n"
    "  m          load test: all attached servos jump +/-300 us together, 10 times\n"
    "  x          all servos off (stop pulses)\n"
    "Suggested order: s 1, c, w, x  ->  repeat for 2..6  ->  a, m  ->  calibration (see header)."));
}

void startLoadTest() {
  if (!anyAttached()) { Serial.println("  attach servos first (a)"); return; }
  sel = 0;
  setSel(US_CENTRE);
  loadCycle = 0;
  loadT0 = millis();
  mode = LOADTEST;
  Serial.println("  load test: watch for resets, dimming LEDs or servos that stall. Stops by itself.");
}

void handle(String line) {
  line.trim();
  if (line.length() == 0) return;
  if (mode != IDLE) { mode = IDLE; Serial.println("  stopped"); }
  String cmd = line, arg = "";
  int sp = line.indexOf(' ');
  if (sp > 0) { cmd = line.substring(0, sp); arg = line.substring(sp + 1); arg.trim(); }
  int n = arg.toInt();

  if (cmd == "?") help();
  else if (cmd == "i") status();
  else if (cmd == "s") {
    if (n < 0 || n > NS) { Serial.println("  s 1..6, or s 0 for all"); return; }
    sel = n;
    if (n > 0) attachOne(n - 1);
    status();
  }
  else if (cmd == "a") { for (int i = 0; i < NS; i++) attachOne(i); sel = 0; status(); }
  else if (cmd == "c") { setSel(US_CENTRE); status(); }
  else if (cmd == "p") { if (arg.length() == 0) { Serial.println("  p US, e.g. p 1600"); return; } setSel(n); status(); }
  else if (cmd == "+") nudgeSel(+10);
  else if (cmd == "-") nudgeSel(-10);
  else if (cmd == "++") nudgeSel(+100);
  else if (cmd == "--") nudgeSel(-100);
  else if (cmd == "l") { sweepLo = clampUs(n); if (sweepLo >= sweepHi) sweepLo = sweepHi - 10; status(); }
  else if (cmd == "h") { sweepHi = clampUs(n); if (sweepHi <= sweepLo) sweepHi = sweepLo + 10; status(); }
  else if (cmd == "w") {
    if (!anyAttached()) { Serial.println("  attach a servo first (s N or a)"); return; }
    sweepPos = US_CENTRE; sweepDir = +1; mode = SWEEP;
    Serial.printf("  sweeping %d..%d us. Note which way each servo turns as the pulse gets LONGER.\n", sweepLo, sweepHi);
  }
  else if (cmd == "m") startLoadTest();
  else if (cmd == "x") detachAll();
  else Serial.println("  unknown command, ? for help");
}

void setup() {
  Serial.begin(115200);
  unsigned long t0 = millis();
  while (!Serial && millis() - t0 < 3000) delay(10);
  ESP32PWM::allocateTimer(0);
  ESP32PWM::allocateTimer(1);
  ESP32PWM::allocateTimer(2);
  ESP32PWM::allocateTimer(3);
  for (int i = 0; i < NS; i++) us_[i] = US_CENTRE;

  esp_reset_reason_t r = esp_reset_reason();
  Serial.println("\n=== BBD2 servo bench test ===");
  if (r == ESP_RST_BROWNOUT) {
    Serial.println("!!! LAST RESET WAS A BROWNOUT: the board's supply dipped. Check the shared ground,");
    Serial.println("!!! that the servos are on the 5 V supply (not USB), and the capacitors.");
  } else {
    Serial.printf("reset reason %d (1 = power-on, 3 = software, 9 = brownout)\n", (int)r);
  }
  Serial.println("Nothing is moving yet. Type ? and Enter.");
}

String buf;

void loop() {
  while (Serial.available()) {
    char ch = (char)Serial.read();
    if (ch == '\n' || ch == '\r') { if (buf.length()) handle(buf); buf = ""; }
    else buf += ch;
  }

  unsigned long now = millis();
  if (mode == SWEEP && now - lastStep >= 20) {          // 5 us per 20 ms: ~4 s end to end at 1000 us
    lastStep = now;
    sweepPos += 5 * sweepDir;
    if (sweepPos >= sweepHi) { sweepPos = sweepHi; sweepDir = -1; Serial.printf("  at high limit %d us\n", sweepHi); }
    if (sweepPos <= sweepLo) { sweepPos = sweepLo; sweepDir = +1; Serial.printf("  at low limit %d us\n", sweepLo); }
    setSel(sweepPos);
  }

  if (mode == LOADTEST && now - lastStep >= 600) {
    lastStep = now;
    int v = (loadCycle % 2 == 0) ? US_CENTRE + 300 : US_CENTRE - 300;
    setSel(v);
    loadCycle++;
    Serial.printf("  load step %d/20 -> %d us (t = %lu ms)\n", loadCycle, v, now - loadT0);
    if (loadCycle >= 20) {
      setSel(US_CENTRE);
      mode = IDLE;
      Serial.println("  load test done, all at centre. No reset message above = power is OK.");
    }
  }
}
