# Laporan teknis sementara — UAS Sistem Aktuator
## Vision-Based Robotic Sorting System for Paint Quality Inspection Using Dual ESP32 Microcontrollers and 4-DOF Robot Arm
**Tanggal:** 10 Desember 2026 | **Status:** Pre-commissioning, belum demonstrasi fisik end-to-end.

### Abstrak
Proyek merancang sistem inspeksi kualitas berbasis visi untuk menyortir bola pingpong sebagai representasi produk setelah pengecatan. ESP32-CAM mengirim gambar ke Flask; OpenCV mengidentifikasi kandidat bola dan mengukur proporsi warna HSV. Keputusan PASS atau REJECT dari tiga frame konsisten menjadi masukan pengendali ACEBOTT ESP32 untuk empat aktuator MG90S. Perintah robot menggunakan pose Teach & Repeat dan komunikasi serial. Versi ini menyertakan dashboard, simulator, firmware, dan pipeline commissioning; efektivitas fisik belum diukur.

### 1. Pendahuluan
Inspeksi warna dan pemindahan produk merupakan contoh otomasi proses produksi. Prototipe bertujuan menunjukkan hubungan persepsi, keputusan, komunikasi dan aktuasi. Bola kuning/oranye mewakili produk dicat, putih belum dicat. Kamera tunggal hanya mengamati permukaan yang terlihat, bukan seluruh kualitas pengecatan.

### 2. Perancangan
![Arsitektur](system-design.svg)

ESP32-CAM menggunakan HTTP JPEG; laptop menjalankan Flask dan OpenCV. Kandidat bola dipisahkan dari alas gelap menggunakan kontur, kebulatan dan disk bagian dalam. Kriteria awal PASS: kuning ≥65%, putih ≤22%; REJECT: putih ≥65%, kuning ≤15%; selain itu HOLD. Tiga frame harus sepakat dan posisi/ukuran stabil. Threshold belum dikalibrasi dari dataset fisik. MCU robot menggunakan PWM 50 Hz, empat sinyal GPIO 5,16,17,18. Teach & Repeat menyimpan empat perintah sudut untuk tiap pose, bukan inverse kinematics. Serial ACK tidak membuktikan posisi aktual atau benda telah jatuh.

### 3. Implementasi dan pengujian
| Komponen | Bukti / status |
|---|---|
| MCU ACEBOTT | Upload dan counter serial dilaporkan berhasil |
| 4 MG90S | Gerakan individual dilaporkan berhasil, akurasi posisi belum diukur |
| ESP32-CAM | Snapshot kedua warna pada 640 × 480 ditampilkan di dashboard |
| Flask | Dashboard berjalan; hasil screenshot READY, belum ada hasil klasifikasi aktual |
| Software | 9 unit test sintetis/mock lulus; sintaks Python/JS diperiksa |
| Firmware baru | Source tersedia, belum dikompilasi atau diuji pada hardware |
| Robot fisik | Perakitan dan kalibrasi belum selesai |
| Sorting fisik | Belum diuji |

### 4. Rencana evaluasi fisik
Uji minimal 5 bola per kelas sebagai target. Catat ground truth, keputusan, hasil bin aktual, waktu siklus, kegagalan dan HOLD. Akurasi klasifikasi = keputusan benar / semua sampel yang diuji (HOLD dicatat terpisah); keberhasilan sortir = bola masuk bin benar / percobaan sortir. Jangan mengisi metrik sebelum pengujian.

### 5. Kesimpulan sementara
Rancangan dua MCU, dashboard dan source code tersedia. Subsistem kamera dan servo individual telah menunjukkan fungsi dasar berdasarkan laporan pengguna. Validasi akhir bergantung pada penyelesaian mekanik, suplai daya, kalibrasi kamera dan pose, serta pengujian integrasi. Video demonstrasi ditargetkan Minggu, 13 Desember 2026 sore. Tidak ada klaim bahwa sistem sudah autonomous secara fisik.

### Referensi
- ACEBOTT, QD022 4 DOF Robot Arm Kit for ESP32: https://acebott.com/docs/qd022-4-dof-robot-arm-kit-for-esp32/
- ACEBOTT, Servo Motor Calibration: https://acebott.com/docs/servo-motor-calibration-for-accurate-robot-arm-movement/
- OpenCV, Color space conversion and image thresholding: https://docs.opencv.org/4.x/
