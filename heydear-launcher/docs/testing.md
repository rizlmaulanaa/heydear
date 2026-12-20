# Pengujian 19 Desember 2026

Jalankan `./tests/run.sh` dari direktori proyek. Untuk memperbarui gambar pratinjau gunakan `./tests/run.sh docs`. Tes membaca desktop ID yang terpasang pada mesin target. Jumlah aplikasi bisa berubah.

| Pemeriksaan | Hasil |
| --- | --- |
| bash -n, qmllint Qt 6, metadata KPackage | Lulus |
| Pemasangan KPackage dua kali, verifikasi isi, penghapusan dua kali | Lulus di XDG_DATA_HOME sementara |
| Cadangan privat dua berkas konfigurasi dan daftar panel | Lulus di XDG_STATE_HOME sementara |
| Pemilihan dock ambigu, pencegahan duplikasi, perubahan di tengah proses dan pengembalian susunan widget | Lulus dengan data uji adapter, tanpa PlasmaShell aktif |
| Dua halaman, ukuran, enam favorit dan 80 aplikasi dari sistem | Lulus di Qt offscreen |
| Memilih kategori, kembali ke semua aplikasi, Z–A, panah dan Esc | Lulus di Qt offscreen |
| Pencarian konsole melalui model KRunner | Lulus di Qt offscreen |
| Dialog Plasma, pusat horizontal, tepi bawah tetap, buka ulang dua kali | Lulus di Qt offscreen |
| Shift+klik, klik kanan serta penonaktifan penghubung | Lulus dengan tombol uji Qt |
| Dry-run | Membaca dock aktual dari berkas konfigurasi. Akses bus sesi ditolak di lingkungan pengembangan |

## Perbaikan 1.0.1

Pengujian Qt offscreen pada skala 100% dan 110% memeriksa wilayah yang dikirim ke KWindowEffects. Batasnya masuk satu piksel dari tepi kaca, pusatnya termasuk dan keempat sudutnya dikecualikan. Pengujian diulang saat berpindah dari beranda ke grid dan kembali. ToolTipArea uji dinonaktifkan saat popup terbuka dan aktif lagi sesudahnya. Pembaruan KPackage dengan salinan paket 1.0.0 di direktori sementara berhasil, termasuk cadangan dan penolakan paket yang telah dimodifikasi. Hasil visual compositor dan tooltip Kickoff asli masih memerlukan verifikasi Wayland.

## Menu daya 1.1.0 dan kategori

Tes katalog membuat entri aplikasi uji dan membangun ulang indeks KDE di direktori data dan cache sementara. Saat Gallery tetap terbuka, jumlah aplikasi berubah 77 → 78 → 77 dan aplikasi ditemukan dalam Education. Data pengguna dikecualikan dari indeks sementara.

Tes UI memeriksa navigasi empat opsi, pembatalan lewat Esc dan Enter, fokus awal Batal, konfirmasi yang tidak aktif di preview, pemulihan pencarian, serta area blur dan posisi popup pada skala 100% dan 110%. Tes sinyal memakai komponen PowerMenu terisolasi tanpa backend sesi. Ia memeriksa jeda klik ganda dan perubahan izin tanpa mengirim permintaan daya ke sistem.

## Dropdown 1.2.0

Tes Qt membuka Session dan Power tanpa mengubah ukuran launcher. Tes memeriksa posisi menu di atas tombol, tombol panah, Esc, klik di luar menu, klik ulang pada tombol, fokus Cancel, penyimpanan posisi gulir dan teks pencarian, serta enam sinyal konfirmasi terisolasi. Dalam preview, semua tindakan sesi dan daya diblokir pada langkah persetujuan.

## Perilaku dropdown 1.2.1

Tes klik berulang pada jendela pratinjau Qt di 1.2.0 tidak mendeteksi kegagalan di PlasmaCore.Dialog. Reproduksi di dialog Plasma versi 1.2.0 menunjukkan bahwa Session tetap terbuka setelah klik kedua. Tes regresi menjalankan urutan klik pada tombol asli di dalam PlasmaCore.Dialog secara offscreen, memeriksa kedua status tombol setelah setiap klik, perpindahan dua arah, klik di luar dropdown, dan perlindungan terhadap klik yang mengenai All apps di bawahnya. Preview juga menguji pembatalan konfirmasi saat berpindah dari Shut Down ke Session atau dari Log Out ke Power, tanpa mengeksekusi tindakan.

## Menu aplikasi 1.5.0 · 20 Desember 2026

Tes `tests/context.py` memakai Kicker dan TasksModel KDE di luar panel aktif. Uji klik kanan, Shift+F10, Menu, Esc, klik di luar, tambah/lepas pin, favorit kosong dan lebih dari enam, hasil pencarian, serta perubahan pemilik baris lulus. Pemeriksaan paket mengenali Firefox dari Pacman dan aplikasi Flatpak pengguna dan sistem. Eksekusi penghapusan diblokir di preview.

Tes `../control-center/tests/launcher_panels.py` membuka menu klik kanan dari kedua posisi di PlasmaCore.Dialog offscreen. Upgrade 1.4.1 ke 1.5.0 diperiksa dalam direktori XDG sementara dengan verifikasi cadangan dan idempotensi. Pada sesi Wayland, pastikan favorit tetap ada setelah popup ditutup dan dibuka kembali, lalu uji pin dan lepas pin satu aplikasi. Batalkan penghapusan di tahap tinjauan.

## Perlu diverifikasi pada sesi Wayland

1. Coba `./preview.sh`. Buka All apps, gulir, coba kategori, cari aplikasi dan gunakan Enter. Pastikan aplikasi terbuka dan menu tertutup.
2. Setelah dry-run sesuai, jalankan `./install.sh --apply`. Klik ikon dock dan periksa jarak popup ke dock, sudut, blur, fokus, klik di luar dan tampilan di atas jendela maximized.
3. Uji Shift+klik, klik kanan, Meta dan ikon top bar. Pastikan Kickoff dan dock lama tetap berfungsi.
4. Cek riwayat file dan folder, pencarian file dan Pengaturan Sistem. Uji kunci layar saat siap. Buka dropdown Session dan Power bergantian, periksa posisi di atas tombol, pilih satu tindakan lalu tekan Esc. Pastikan tidak muncul dialog layar penuh.
5. Setelah login berikutnya periksa kembali widget. Untuk menguji rollback gunakan `./uninstall.sh` lalu pastikan klik biasa kembali membuka Kickoff.

Tes otomatis tidak menjalankan aplikasi hasil pencarian, mengunci layar, meminta logout, mengubah panel aktif atau memulai ulang Plasma. Pratinjau tersimpan memakai latar uji Qt. Riwayat sesi tidak tersedia dalam pengujian offscreen.
