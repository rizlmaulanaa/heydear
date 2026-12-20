# Arsitektur modular HeyDEar

Control Center mengelola paket pengguna Plasma. Setiap modul tetap memiliki pemasang mandiri, sumber QML dan prosedur cadangan sendiri. Tidak ada layanan latar tambahan. Sumber Plasmoid yang disalin ke Plasma tetap berada di bawah `plasmoids/` dan memiliki versi di `metadata.json`.

## Susunan minimal untuk Launcher

```text
heydear/
  heydear
  control-center/
  heydear-launcher/
    module.json
    install.sh
    plasmoids/
    scripts/
    native/
    …
```

Salin folder modul lengkap. Gunakan `./heydear` dari akar proyek. Penemuan modul dilakukan saat aplikasi dibuka. Modul yang tersedia bisa dipasang melalui Control Center. Tidak ada pengunduhan modul atau instalasi dependensi otomatis.

## Pembagian tanggung jawab

| Lokasi | Fungsi |
| --- | --- |
| `heydear-*/module.json` | Nama, deskripsi, warna, panduan dan pesan penonaktifan atau pencopotan. |
| `migrate.py` | Pemeriksaan konflik, cadangan privat, pemindahan data lama dan pembaruan jalur pemulihan Top Bar. |
| `registry.py` | Identitas plugin, adapter yang didukung, pemeriksaan berkas, pemetaan perintah, editor dan dukungan update. |
| `modules.py` | Inventaris sesi lewat D-Bus, cadangan informasi dari disk, perbandingan versi dan status widget. |
| `lifecycle.py` | Operasi yang menulis keadaan modul, penguncian operasi, pemeriksaan perubahan panel dan pemulihan preferensi. |
| `reload.py` | Konfirmasi terpisah, pencadangan, restart Plasma Shell dan pemeriksaan koneksi widget. |
| `main.py` dan `settings.py` | Navigasi Control Center, dialog operasi dan editor tertanam. |
| `i18n.py` dan `reports.py` | Terjemahan antarmuka dan keluaran perintah. |

## Kontrak modul

Manifest versi 1 memakai `schema`, `key`, `name`, `description`, `color`, `guide`, `off_note` dan `remove_note`. Kunci harus cocok dengan folder `heydear-<key>`. Kode memeriksa ID plugin terhadap paket KDE dan membatasi perintah pada adapter bawaan. Gunakan sumber proyek tepercaya karena pemasang tetap menjalankan skrip lokal.

Untuk menambah modul baru, daftarkan adapter di `registry.py` dan tambahkan manifest, ikon, terjemahan serta pengujian. Sediakan dukungan khusus bila cara aktivasi atau pengaturannya berbeda dari widget panel yang ada. Modul seperti lock screen memerlukan backend tersendiri. Menyalin sebuah manifest saja belum membuat backend baru.

| Modul | Ketergantungan utama | Editor di Control Center | Update paket |
| --- | --- | --- | --- |
| Top Bar | Panel atas KDE yang kompatibel | Kaca | Ya |
| Launcher | Kickoff dan Icons-only Task Manager di panel bawah | Pratinjau terpisah | Ya |
| Dock | Panel bawah KDE yang kompatibel | Kaca dan indikator | Ya |

## Muat ulang dengan persetujuan

**Overview → Reload Plasma…** atau **Ringkasan → Muat ulang Plasma…** berada di sebelah tombol **Refresh**. Tombol aktif jika Control Center terhubung ke Plasma, Konsole tersedia dan setidaknya satu modul HeyDEar aktif. Seluruh Plasma Shell akan dimuat ulang, termasuk panel lain. Tombol ini membuka pertanyaan di Konsole. Jawaban kosong atau pembatalan mempertahankan sesi. Konfirmasikan dengan `yes` atau `ya` jika siap.

Controller memeriksa ulang proses Plasma, versi paket dan identitas seluruh widget HeyDEar yang aktif setelah persetujuan. Skrip cadangan dari modul aktif pertama dengan versi yang terbaca menyalin konfigurasi semua panel satu kali. Ia memakai kunci operasi yang sama dengan pemasangan. Jika pemeriksaan atau cadangan gagal, restart tidak dijalankan. Setelah restart, controller menunggu koneksi widget HeyDEar yang aktif sebelumnya. Pemeriksaan koneksi tidak membuktikan hasil render atau versi QML di memori.

Untuk pemeriksaan tanpa perubahan, jalankan dari direktori proyek di dalam sesi Plasma aktif.

```bash
python3 -B control-center/reload.py --check
```

Untuk memilih skrip cadangan secara manual, tambahkan nama modul aktif (`topbar`, `launcher` atau `dock`) setelah `reload.py`. Jika Konsole tidak tersedia, kode widget baru juga dimuat pada login berikutnya. Skrip mandiri Top Bar tetap dapat digunakan tanpa Control Center.

## Verifikasi pengembangan

```bash
python3 -B control-center/check.py
python3 -B control-center/tests/migration.py
python3 -B control-center/tests/branding.py
python3 -B control-center/tests/modular.py
python3 -B control-center/tests/cycle.py
python3 -B control-center/tests/launcher_panels.py
```

Pengujian di lingkungan pengembangan memakai Qt offscreen dan direktori XDG sementara untuk operasi tulis. Pengujian memasang paket lokal dengan KPackage asli dan menyimulasikan panel serta restart. Pengujian Wayland langsung tetap diperlukan untuk verifikasi visual dan restart nyata di desktop pengguna.
