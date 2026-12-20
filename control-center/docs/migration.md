# Migrasi HeyrmOS ke HeyDEar

## Data pengguna

Jalur ini relatif terhadap `XDG_CONFIG_HOME` untuk pengaturan dan `XDG_STATE_HOME` untuk data lainnya. Nilai bawaan adalah `~/.config` dan `~/.local/state`.

| Sebelum | Sesudah |
| --- | --- |
| `heyrmos.ini` | `heydear.ini` |
| `heyrmos/` | `heydear/` |
| `heyrm-topbar/` | `heydear/topbar/` |
| `heyrm-launcher/` | `heydear/launcher/` |
| `heyrm-dock/` | `heydear/dock/` |

Jalankan `python3 -B control-center/migrate.py --check` untuk melihat rencana. Opsi `--apply` menyalin sumber ke direktori cadangan privat dan memperbarui jalur absolut `baseline` setelah memeriksa hash berkas asal. Saat migrasi data dilakukan tanpa pengaturan bahasa sebelumnya, skrip membuat `heydear.ini` dengan bahasa Inggris. Versi lama dapat membaca data yang sama lewat tautan. Pintasan menu dan paket Plasma diperbarui terpisah.

## Pemulihan

Jika terjadi kesalahan saat pemindahan, skrip mencoba membalikkan operasi yang sudah dilakukan. Salinan awal tetap disimpan. Jika ada konflik atau listrik terputus, jangan hapus salah satu versi. Tutup Control Center dan periksa `paths.json` di cadangan `heydear-data-*` untuk melihat pasangan jalur asli dan baru. Simpan salinan kedua versi di lokasi privat sebelum memulihkan berkas secara selektif. Periksa kembali `baseline` jika memulihkan Top Bar dari salinan lama. Jalankan pemeriksaan migrasi serta `./heydear-topbar/uninstall.sh --dry-run` untuk memeriksa jalur cadangan awal tanpa melepas widget.

## Pengujian 20 Desember 2026

- Migrasi dengan salinan data asli, pengulangan, konflik, operasi bersamaan, cadangan rusak dan pembatalan setelah kegagalan pembuatan tautan lulus.
- Pengujian bahasa Indonesia, Inggris, lalu Indonesia kembali lulus untuk Control Center, CLI dan pembaca QML ketiga modul sesudah tautan lama dilepas di direktori sementara.
- Pemeriksaan data pengguna mencakup 726 berkas. Satu perubahan isi yang diharapkan adalah jalur cadangan awal Top Bar. Identitas panel, tata letak, pin dan ID paket dipertahankan. Dalam berkas konfigurasi applet Plasma, hanya nilai status Top Bar `runToken` dan `ack` yang berubah. Keduanya sinkron dan menunjukkan status aktif.
- Versi lokal Top Bar 1.6.3, Launcher 1.5.2 dan Dock 1.0.1 sesuai dengan sumber proyek. Setiap modul hanya tercatat satu kali dalam konfigurasi panel.
- Uji Qt offscreen mencakup 30 siklus peluncur bergantian dari kedua panel, menu klik kanan, kalender, tray, dock, pergantian modul dan pemulihan pengaturan. NetSpeed diuji dengan objek QML pasif bertipe daftar string.
- Verifikasi sesi Wayland langsung masih diperlukan. Saat siap, gunakan **Overview → Reload Plasma…** di Control Center dan konfirmasikan di Konsole atau masuk kembali. Periksa logo Top Bar, jam, tray, Dock, menu aplikasi dan indikator jaringan. Aplikasi tetap terbuka selama muat ulang Plasma Shell.

```bash
python3 -B control-center/tests/migration.py
python3 -B control-center/check.py
python3 -B control-center/tests/modular.py
python3 -B control-center/tests/cycle.py
HEYDEAR_LAUNCHER_CYCLES=30 python3 -B control-center/tests/launcher_panels.py
./heydear-topbar/tests/run.sh
./heydear-launcher/tests/run.sh
./heydear-dock/tests/run.sh
```
