# Commissioning checklist — Sunday 13 December 2026

## 1. Mechanical and electrical
- Finish gripper linkage, base, horn alignment, screws; check cable slack and accessible power switch. Support arm before power-off. Do not force shafts or energized linkages.
- Verify actual pin map and power rail using board silkscreen and vendor documentation. H1/GPIO5 base, H2/GPIO16 shoulder, H3/GPIO17 elbow, H4/GPIO18 gripper. Servo orange = signal, red = rated regulated servo supply, brown = GND. Use common GND if external servo supply; do not feed two positive rails together. Use suitable supply sized for simultaneous servo current; no USB-only four-servo load. Avoid unverified lithium cells.
- Upload firmware with Arduino IDE, ESP32 Dev Module, ESP32Servo 6.0.0, 115200. Do not energize actuator rail until the expected initial position is safe. This release has no joystick firmware and no remote emergency stop; keep physical power switch accessible, supervise all motion.

## 2. Teach and repeat
- First test each unloaded joint using the earlier calibration sketch. 1500 µs is the midpoint of 1000–2000 µs, not an actual measured 90° angle. Reinstall horn according to manual; do not impose a common offset based on photo.
- Firmware starts disarmed. `PING` → `ACK PONG IQC3`. `STATUS` → `DISARMED` before arming.
- `ARM a b c d` sets initial command positions; replace letters with four measured safe command values near the supported physical arm pose. **Never send ARM using arbitrary angles**; initial PWM can cause a sudden jump. Test with support, no payload and space clear. `MOVE a b c d` changes each command gradually. Change one joint by a small amount first; keep other joint commands unchanged. Initial bounds 60–120 are conservative software bounds, not proven mechanical limits. If a joint requires a different range, revise firmware `lo`/`hi` only after physical tests and mirror those bounds in the JSON. No generic angle is guaranteed safe.
- Record and independently test all poses: HOME → APPROACH → PICK_OPEN → PICK_CLOSED → LIFT → PASS_ABOVE/REJECT_ABOVE → PASS_RELEASE/REJECT_RELEASE → PASS_RETREAT/REJECT_RETREAT → HOME. Confirm every interpolated transition is collision-free. Test gripper force and 40 mm ball opening.
- Copy `calibration/poses.json` to `calibration/poses.local.json`, fill four **command** angles per pose, set limits, and set `validated_on_hardware` true only after testing every transition. If connection drops, firmware can continue the current move or hold torque; support arm and use physical power switch if needed. Do not retry a failed motion blindly. A new serial connection may reset the ESP32; check physical HOME before enabling each cycle.

## 3. Camera and vision
- Mount camera above fixed pickup, matte black background, neutral lighting. Verify endpoint. Stop dashboard scan before CLI. Camera classifier uses three frames and assumes a single ball entirely inside fixed ROI; CLI uses default ROI in `vision.py` (adjust consistently if needed).
- Test yellow/white/empty/mixed at fixed position. Save screenshots/logs. Tune thresholds only using actual sample evidence.

## 4. End-to-end and video
- Test dry-run CLI first. Then one supervised live cycle, repeated manually for each ball. Software ACK does not prove motion or release; inspect actual bin. Record 5 yellow + 5 white trials as target, note HOLD and faults, do not fabricate data.
- Film 1–2 minutes: show two MCUs and robot, camera/Flask real capture, CLI live run for each color, actual drop into matching bin, CSV and limitations. If incomplete, record only verified functions and label remaining design as simulation.
