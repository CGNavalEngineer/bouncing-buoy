// Bouncing Buoy Desktop v1 (BBD1): 3-servo heave + tilt platform
// Board: Seeed XIAO ESP32-S3 (any ESP32 works, change the pins). Arduino-ESP32 core 3.x.
// Servos: 3x MG90S (or similar micro metal-gear) on D0, D1, D2. Servo power from a separate 5 V / 3 A supply.
//
// Serial (USB, 115200), one command per line:
//   P <heave_mm> <roll_deg> <pitch_deg>   target pose (sent ~20 Hz by stream_to_model.py)
//   H                                     hold neutral
//   M demo | stream                       mode (demo plays a built-in synthetic sea)
//   T <leg> <us>                          trim offset in microseconds for leg 0..2
//   D <leg> <1|-1>                        servo direction for leg 0..2
//   A <leg> <deg>                         drive one servo to a raw angle (for calibration)
//   S                                     save trims/directions to flash
//   ?                                     print status
// If no P command arrives for 3 s the model falls back to demo mode.

#include <Arduino.h>
#include <Preferences.h>
#include <math.h>

// ---- geometry (must match cad.py / assembly.json) ----
const float ARM_A = 32.0f, LINK_L = 60.0f, RS = 64.0f, HS = 40.0f, RP = 40.0f, OFF_D = 5.0f;
const float LEG_DEG[3] = {90.0f, 210.0f, 330.0f};
float Z0;  // neutral anchor height, computed in setup()

// ---- safety limits ----
const float HEAVE_MAX = 20.0f;   // mm
const float TILT_MAX  = 10.0f;   // deg (vector magnitude)
const float SERVO_MAX = 70.0f;   // deg from neutral
const float VMAX_HEAVE = 120.0f; // mm/s
const float VMAX_TILT  = 60.0f;  // deg/s
const float SMOOTH_HZ  = 2.5f;   // follower bandwidth

// ---- servo output ----
const int PINS[3] = {D0, D1, D2};
const float US_PER_DEG = 10.0f;  // MG90S: ~500..2500 us over ~180 deg
int   trimUs[3] = {0, 0, 0};
int   dirSign[3] = {1, 1, 1};
const int PWM_HZ = 50, PWM_BITS = 14;

Preferences prefs;
enum Mode { DEMO, STREAM, HOLD };
Mode mode = DEMO;
unsigned long lastCmdMs = 0;

struct Pose { float h, roll, pitch; };
Pose target = {0, 0, 0}, cur = {0, 0, 0}, vel = {0, 0, 0};

void writeUs(int leg, float us) {
  us = constrain(us, 500.0f, 2500.0f);
  uint32_t duty = (uint32_t)(us / 20000.0f * ((1 << PWM_BITS) - 1));
  ledcWrite(PINS[leg], duty);
}

void servoDeg(int leg, float deg) {
  deg = constrain(deg, -SERVO_MAX, SERVO_MAX);
  writeUs(leg, 1500.0f + dirSign[leg] * deg * US_PER_DEG + trimUs[leg]);
}

// In-plane inverse kinematics for a 3-RRS platform.
// Platform rotation R = Ry(pitch) * Rx(roll); parasitic x/y/yaw (<0.5 mm) is ignored.
bool solveIK(const Pose &p, float outDeg[3]) {
  float r = radians(p.roll), q = radians(p.pitch);
  float cr = cosf(r), sr = sinf(r), cq = cosf(q), sq = sinf(q);
  // R = Ry(q) * Rx(r)
  float R[3][3] = {{cq, sq * sr, sq * cr}, {0, cr, -sr}, {-sq, cq * sr, cq * cr}};
  for (int i = 0; i < 3; i++) {
    float f = radians(LEG_DEG[i]);
    float ux = cosf(f), uy = sinf(f), tx = -sinf(f), ty = cosf(f);
    float lx = RP * ux + OFF_D * tx, ly = RP * uy + OFF_D * ty;      // anchor in platform frame
    float ax = R[0][0] * lx + R[0][1] * ly, ay = R[1][0] * lx + R[1][1] * ly;
    float az = R[2][0] * lx + R[2][1] * ly + Z0 + p.h;
    float rr = ax * ux + ay * uy;                                    // radial coordinate
    float dx = rr - RS, dz = az - HS;
    float Rr = sqrtf(dx * dx + dz * dz);
    float K = (LINK_L * LINK_L - Rr * Rr - ARM_A * ARM_A) / (2 * ARM_A);
    if (fabsf(K / Rr) > 1.0f) return false;
    float al = atan2f(dz, dx), c = acosf(K / Rr);
    float t1 = -al + c, t2 = -al - c;
    t1 = atan2f(sinf(t1), cosf(t1)); t2 = atan2f(sinf(t2), cosf(t2));
    float th = fabsf(t1) < fabsf(t2) ? t1 : t2;
    outDeg[i] = degrees(th);
    if (fabsf(outDeg[i]) > SERVO_MAX) return false;
  }
  return true;
}

void clampPose(Pose &p) {
  p.h = constrain(p.h, -HEAVE_MAX, HEAVE_MAX);
  float m = sqrtf(p.roll * p.roll + p.pitch * p.pitch);
  if (m > TILT_MAX) { p.roll *= TILT_MAX / m; p.pitch *= TILT_MAX / m; }
}

// critically damped follower with velocity limit
void follow(float &x, float &v, float tgt, float vmax, float dt) {
  float w = 2 * PI * SMOOTH_HZ;
  float a = w * w * (tgt - x) - 2 * w * v;
  v += a * dt;
  v = constrain(v, -vmax, vmax);
  x += v * dt;
}

Pose demoPose(float t) {
  // synthetic sea: a few swell + wind-sea components; tilt = -horizontal accel / g
  const float A[5] = {9, 5, 3.5, 2.5, 1.5}, T[5] = {11.0, 8.3, 6.1, 4.7, 3.6}, D[5] = {20, 35, 10, 60, -15};
  const float P0[5] = {0, 1.3, 2.9, 4.1, 5.3};
  Pose p = {0, 0, 0};
  for (int k = 0; k < 5; k++) {
    float w = 2 * PI / T[k], ph = w * t + P0[k];
    p.h += A[k] * cosf(ph);
    float kk = w * w / 9.81f / 1000.0f * 150.0f;   // wave number at 1:150 (rad per mm of model drift)
    float slope = degrees(A[k] * kk * sinf(ph)) * 2.0f;  // x2 tilt exaggeration for visibility
    p.roll  += slope * sinf(radians(D[k]));
    p.pitch += slope * cosf(radians(D[k]));
  }
  return p;
}

void loadPrefs() {
  prefs.begin("bbd1", true);
  for (int i = 0; i < 3; i++) {
    trimUs[i] = prefs.getInt(("t" + String(i)).c_str(), 0);
    dirSign[i] = prefs.getInt(("d" + String(i)).c_str(), 1);
  }
  prefs.end();
}

void savePrefs() {
  prefs.begin("bbd1", false);
  for (int i = 0; i < 3; i++) {
    prefs.putInt(("t" + String(i)).c_str(), trimUs[i]);
    prefs.putInt(("d" + String(i)).c_str(), dirSign[i]);
  }
  prefs.end();
}

void status() {
  Serial.printf("mode=%s  pose h=%.1f roll=%.1f pitch=%.1f  trims=%d,%d,%d dirs=%d,%d,%d\n",
                mode == DEMO ? "demo" : mode == STREAM ? "stream" : "hold", cur.h, cur.roll, cur.pitch,
                trimUs[0], trimUs[1], trimUs[2], dirSign[0], dirSign[1], dirSign[2]);
}

void handleLine(String s) {
  s.trim();
  if (!s.length()) return;
  char c = toupper(s[0]);
  String rest = s.substring(1); rest.trim();
  if (c == 'P') {
    float h, r, p;
    if (sscanf(rest.c_str(), "%f %f %f", &h, &r, &p) == 3) {
      target = {h, r, p}; clampPose(target);
      mode = STREAM; lastCmdMs = millis();
    }
  } else if (c == 'H') { mode = HOLD; target = {0, 0, 0}; }
  else if (c == 'M') { mode = rest.startsWith("s") ? STREAM : DEMO; lastCmdMs = millis(); }
  else if (c == 'T') { int i, us; if (sscanf(rest.c_str(), "%d %d", &i, &us) == 2 && i >= 0 && i < 3) trimUs[i] = us; }
  else if (c == 'D') { int i, d; if (sscanf(rest.c_str(), "%d %d", &i, &d) == 2 && i >= 0 && i < 3) dirSign[i] = d >= 0 ? 1 : -1; }
  else if (c == 'A') { int i; float d; if (sscanf(rest.c_str(), "%d %f", &i, &d) == 2 && i >= 0 && i < 3) { mode = HOLD; servoDeg(i, d); delay(800); } }
  else if (c == 'S') { savePrefs(); Serial.println("saved"); }
  else if (c == '?') status();
}

void setup() {
  Serial.begin(115200);
  Z0 = HS + sqrtf(LINK_L * LINK_L - powf(RP - (RS - ARM_A), 2));
  loadPrefs();
  for (int i = 0; i < 3; i++) { ledcAttach(PINS[i], PWM_HZ, PWM_BITS); servoDeg(i, 0); }
  delay(500);
  Serial.println("BBD1 ready. Send ? for status.");
}

void loop() {
  static String line;
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { handleLine(line); line = ""; }
    else if (line.length() < 80) line += ch;
  }
  if (mode == STREAM && millis() - lastCmdMs > 3000) mode = DEMO;

  static unsigned long last = micros();
  unsigned long now = micros();
  if (now - last < 5000) return;          // 200 Hz control loop
  float dt = (now - last) * 1e-6f; last = now;

  if (mode == DEMO) { target = demoPose(millis() * 0.001f); clampPose(target); }
  if (mode == HOLD) target = {0, 0, 0};

  follow(cur.h, vel.h, target.h, VMAX_HEAVE, dt);
  follow(cur.roll, vel.roll, target.roll, VMAX_TILT, dt);
  follow(cur.pitch, vel.pitch, target.pitch, VMAX_TILT, dt);

  float deg[3];
  if (solveIK(cur, deg)) for (int i = 0; i < 3; i++) servoDeg(i, deg[i]);
}
