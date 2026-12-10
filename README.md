# Vision-Based Robotic Quality Control

**Release v0.3.0 — pre-commissioning / 10 December 2026**

Prototipe UAS Sistem Aktuator: dua MCU ESP32 dan robot arm ACEBOTT QD022 4-DOF untuk simulasi inspeksi kualitas pengecatan. Bola pingpong kuning/oranye = PASS, putih = REJECT, hasil tidak meyakinkan = HOLD. Ini adalah klasifikasi berbasis aturan HSV, bukan deep learning.

![Rancangan sistem](docs/system-design.svg)

## Status yang dapat dipertanggungjawabkan
- MCU ACEBOTT berhasil di-upload, COM3/115200 baud diuji; empat MG90S dilaporkan bergerak secara individual.
- Flask v2 berjalan di laptop pengguna; ESP32-CAM mengirim snapshot bola putih dan kuning 640 × 480 (screenshot pengujian 10 Desember 2026). Screenshot menunjukkan READY, sehingga klasifikasi aktual belum terbukti.
- Mekanik belum selesai; posisi gripper, joint limits, daya empat servo, repeatability, keberhasilan pick & place, dan integrasi serial firmware baru belum diverifikasi.
- Sembilan unit test Python (gambar sintetis dan motion transport tiruan) lulus di lingkungan penyusunan. Sintaks Python dan JavaScript diperiksa. Firmware belum dikompilasi di Arduino IDE; Flask server baru dan kamera nyata tidak diuji ulang di lingkungan tersebut (Flask/pyserial tidak terpasang).
- Video live demo ditargetkan Minggu sore, 13 Desember 2026. Jangan menyatakan hasil target sebagai hasil aktual.

## Quick start (Windows)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:CAMERA_URL="http://192.168.1.18/capture"
$env:CAMERA_FLIP="none"
.\.venv\Scripts\python.exe app.py
```
Buka http://127.0.0.1:5000. Gunakan Demo simulation (sintetis), atau Kamera nyata / dry run (snapshot aktual). Tes kamera hanya memeriksa koneksi. Capture & inspect mencatat inspeksi; Start preview tidak mencatat log. Stop server lama jika port 5000 terpakai. Set IP jika DHCP berubah. Alas hitam doff, satu bola di tengah ROI, pencahayaan putih. Tidak ada gerakan fisik dari dashboard ini.

Untuk visualisasi tanpa Python, buka `docs/simulator.html` secara langsung di browser. Simulasi tidak memakai kamera atau servo.

## Arsitektur dan source tree
- `app.py`, `vision.py`, `templates/`, `static/`: dashboard dan algoritma computer vision dari v2.
- `motion.py`: validasi pose, jalur PASS/REJECT, transport serial dengan ACK.
- `commission.py`: CLI integrasi kamera nyata → keputusan → gerakan (satu siklus; default dry run).
- `firmware/robot_arm/robot_arm.ino`: firmware ESP32Servo, PWM 50 Hz, GPIO 5/16/17/18.
- `calibration/poses.json`: template sengaja kosong, live terkunci.
- `docs/`: desain, simulator, commissioning, catatan pengujian dan laporan singkat.
- `tests/`: pengujian sintetis dan motion mock.

## Commissioning (setelah hardware siap)
Lihat [panduan commissioning](docs/commissioning.md). Jangan menyalakan robot yang belum dirakit atau belum dikalibrasi. Firmware tidak mengaktifkan PWM pada boot; perintah ARM tetap dapat menyebabkan gerakan awal. Robot tidak memiliki feedback sudut atau deteksi benturan. Diperlukan pengawasan manusia dan akses pemutus daya. Jangan gunakan USB laptop sebagai suplai 4 servo atau baterai yang spesifikasinya meragukan.

Dry-run CLI (kamera nyata, tidak mengirim perintah robot):
```powershell
.\.venv\Scripts\python.exe commission.py
```
Live hanya setelah kalibrasi lengkap, tes lintasan fisik tanpa bola, konfirmasi HOME, dan persetujuan operator per siklus:
```powershell
.\.venv\Scripts\python.exe commission.py --live --port COM3 --poses calibration/poses.local.json
```
Tutup Serial Monitor dan hentikan preview sebelum CLI. Hasil ACK hanya konfirmasi perintah selesai secara software; pelepasan bola harus diperiksa manual. CLI tidak otomatis retry dan tidak mengklaim sukses fisik. Integrasi gerakan di dashboard dan gravity feeder belum diaktifkan.

## Tests
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Referensi
- [ACEBOTT QD022 official documentation](https://acebott.com/docs/qd022-4-dof-robot-arm-kit-for-esp32/)
- [ACEBOTT servo calibration](https://acebott.com/docs/servo-motor-calibration-for-accurate-robot-arm-movement/)
- [ACEBOTT assembly video](https://www.youtube.com/watch?v=Z_FZgCzGATs)
