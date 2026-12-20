# Pengujian HeyDEar Dock 1.0.0

Pengujian pada 19 Desember 2026 di CachyOS, Plasma 6.8.4, KWin 6.8.4 dan Qt 6.12.1. Jalankan `./tests/run.sh` dengan Node.js, PySide6, qmllint dan kpackagetool6 tersedia. Tes menggunakan konfigurasi panel tersimpan untuk inventaris dan pin. Pemasangan paket uji memakai direktori XDG sementara.

| Uji | Hasil |
|---|---|
| Sintaks Bash, qmllint dan kompilasi seluruh komponen widget dengan Qt | Lulus |
| Adapter Plasma JS di Node, pemasangan ulang, penyimpanan gaya, penolakan status usang dan pelepasan | Lulus pada panel uji |
| KPackage lokal, pasang dua kali, hapus, cadangan konfigurasi, penolakan panel ambigu | Lulus dalam XDG sementara |
| Editor PySide6, pin dari disk, pratinjau tanpa Simpan, slider, reset dan sinyal Simpan | Lulus |
| Qt offscreen 100% dan 110%, mask sudut, perubahan lebar dan jumlah task, aktif, diminimalkan, permintaan perhatian, klik kiri dan kanan, pelepasan dan pemasangan kembali binding | Lulus pada komponen uji dengan modul mask lokal |
| Dry-run | Satu panel bawah 42 px dengan Kickoff, pemisah margin, Icons-only Task Manager dan HeyDEar Launcher. Rencana menambahkan satu widget |

Akses D-Bus sesi pengguna dibatasi di lingkungan pengujian. Tampilan compositor asli, klik pada aplikasi nyata dan persistensi sesudah login belum diverifikasi. Pratinjau tersimpan di [preview.png](preview.png).

## Verifikasi di sesi KDE

- [ ] Setelah memasang, buka HeyDEar Launcher dari grid. Coba Shift+klik untuk Kickoff. Pastikan top bar tidak berubah.
- [ ] Buka dan minimalkan aplikasi, aktifkan grup jendela, uji klik kanan, geser pin dan lihat pratinjau jendela.
- [ ] Periksa sudut kaca di atas latar terang dan gelap, jendela maksimal, fullscreen, mode sembunyi, dan saat lebar dock berubah.
- [ ] Simpan pengaturan lewat `./glass.sh`, buka kembali editor dan cek nilai. Periksa juga setelah Edit Mode dan saat login berikutnya.
- [ ] Jalankan dry-run lagi dan pastikan hanya ada satu HeyDEar Dock. Saat ingin kembali ke tampilan awal, jalankan `./uninstall.sh` dan cek urutan pin.
