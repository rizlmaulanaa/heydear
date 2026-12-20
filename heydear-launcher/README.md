# HeyDEar Launcher · Midnight Glass

Menu aplikasi Qt Quick untuk dock bawah Plasma 6.8. Tampilan awal berisi pencarian, favorit dan riwayat. **All apps** membuka grid lima kolom dengan filter kategori dan urutan A–Z atau Z–A. Menu tumbuh ke atas dari titik tengah dock.

[Pratinjau awal](docs/idle.png) · [All apps](docs/all.png) · [Pencarian](docs/search.png)

## Pembaruan 1.5.2

Launcher mengikuti bahasa bersama di `heydear.ini`. ID widget dan penyimpanan favorit tetap sama.

## Pembaruan 1.5.1

Nama widget, tooltip dan judul pratinjau berubah menjadi **HeyDEar Launcher**. Favorit tetap memakai ID widget yang sama.

## Menu aplikasi 1.5.0

![Menu klik kanan aplikasi](docs/context.png)

Klik kanan aplikasi di Favorit, **All apps**, atau hasil pencarian. Dengan keyboard, sorot aplikasi lalu tekan **Menu** atau **Shift+F10**. Gunakan panah, Tab, Enter dan Esc. Klik di luar untuk menutup menu. Hasil berupa berkas atau perintah tidak mendapat menu aplikasi.

- **Add to Favorites** dan **Remove from Favorites** mengubah favorit HeyDEar yang digunakan bersama oleh Top Bar dan Dock. Geser baris dengan roda mouse, touchpad atau tombol panah jika ada lebih dari enam aplikasi.
- **Pin to Dock** dan **Unpin from Dock** diteruskan ke Icons-only Task Manager di panel yang sama. Pin tersedia juga tanpa modul tampilan HeyDEar Dock.
- **Uninstall…** memeriksa paket lalu membuka [tinjauan](docs/review.png). Pilih **Cancel** untuk batal. **Continue in Konsole** membuka transaksi interaktif dengan konfirmasi pengelola paket. Perhatikan bahwa satu paket bisa berisi beberapa aplikasi. Pacman memerlukan sudo dan memakai `pacman -R`. Flatpak memakai `flatpak uninstall --app` sesuai cakupan pengguna atau sistem. Tidak ada penghapusan data otomatis.
- Entri lokal tanpa pemilik, AppImage dan sumber lain yang tidak dikenali tidak bisa dihapus melalui Launcher. Instalasi memerlukan Konsole untuk meneruskan penghapusan. Preview menyimpan perubahan favorit hanya selama jendela terbuka, menonaktifkan pin Dock dan memblokir eksekusi penghapusan.

Dari Launcher 1.4.1 cukup pilih **Launcher → Update**. Muat ulang Plasma saat siap atau masuk kembali ke sesi KDE.

## Pembaruan 1.4.1

Saat Launcher aktif, tooltip tombol grid di dock menampilkan **HeyDEar Launcher**. Jika dinonaktifkan, label dan keterangan Kickoff dipulihkan. Pilih **Update** di Control Center sebelum memuat ulang Plasma. Reload hanya memuat paket yang sudah terpasang.

## Pembaruan 1.4.0

HeyDEar Top Bar 1.6.0 dan Launcher 1.4.0 berbagi satu menu. Dari logo di atas, menu melebar ke bawah saat membuka All apps. Dari dock, menu tetap muncul di tengah bawah dan tumbuh ke atas. Klik kembali untuk menutup. Shift+klik membuka Kickoff. Jika Launcher dinonaktifkan atau dilepas, logo kembali membuka Kickoff.

## Pembaruan 1.3.0

Pilih bahasa Inggris (bawaan) atau Bahasa Indonesia di sidebar HeyDEar Control Center. Buka kembali launcher untuk memuat pilihan baru. Nama aplikasi dan kategori dari KDE mengikuti bahasa sistem.

## Pembaruan 1.2.1

![Dropdown Session](docs/session.png)

Di kanan bawah, **Session** memuat Lock, Log Out, dan Switch User. **Power** memuat Sleep, Restart, dan Shut Down. Kedua dropdown membuka ke atas di dalam launcher agar tetap muat di atas dock. [Pratinjau Power](docs/power.png) dan [konfirmasi](docs/confirmation.png).

Power dan Session memakai satu dropdown. Klik tombol yang sama untuk menutupnya, atau klik tombol sebelahnya untuk berpindah menu. Klik di area launcher lainnya menutup menu tanpa menjalankan item di bawah kursor. Konfirmasi tertunda dibatalkan saat berganti menu.

Klik salah satu pilihan untuk melihat konfirmasi di menu yang sama. Fokus awal ada di Cancel. Tombol persetujuan menunggu interval klik ganda sistem. Pilihan yang tidak tersedia di sesi KDE dinonaktifkan. Tekan Esc untuk membatalkan atau klik di luar dropdown untuk menutupnya. Pada versi terpasang, konfirmasi akhir langsung meminta tindakan ke KDE. Simpan pekerjaan sebelum mengonfirmasi. Menu daya global KDE, pintasan dan Kickoff tetap seperti sebelumnya.

Daftar aplikasi dan kategori mengikuti basis data menu KDE (KSycoca). Setelah KDE mengenali berkas .desktop baru yang ditampilkan dalam menu, Gallery memuat ulang isi kategori dan mempertahankan kategori terpilih bila tersedia. Program yang hanya dipasang sebagai perintah terminal atau disembunyikan oleh entri desktop dapat tidak muncul. Enam favorit di beranda tetap terpisah.

## Cara memperbarui

Untuk instalasi 1.5.1, 1.5.0, 1.4.1, 1.4.0, 1.3.0, 1.2.1, 1.2.0, 1.1.0, 1.0.1 atau 1.0.0 yang memakai scroll bebas, jalankan `./install.sh --dry-run` lalu `./install.sh --apply` dari Konsole. Installer memeriksa versi berdasarkan isi paket, mencadangkan paket lama beserta konfigurasi, lalu memperbarui berkas lokal. Jika widget sudah terhubung, installer mempertahankan widget itu beserta urutan panel. Simpan pekerjaan, logout dan login kembali untuk memuat kode baru. Tidak perlu mencopot widget.

Area blur mengikuti bentuk kaca, termasuk saat membuka All apps. Ruang bayangan transparan di luar menu dikecualikan. Saat popup terbuka, tooltip Kickoff di dock disembunyikan sementara. Pengaturan global Better Blur DX dan dock tidak ditulis.

## Mencoba

Jalankan di Konsole sebagai pengguna desktop biasa.

```bash
cd ~/project/heydear/heydear-launcher
./preview.sh
```

Pratinjau memakai jendela Qt dengan latar biru polos. Konfirmasi akhir untuk keenam pilihan Session dan Power dinonaktifkan di preview. Peluncuran aplikasi dan pencarian KRunner tetap menggunakan layanan sistem. Esc menghapus kata pencarian, kembali ke halaman awal, lalu menutup jendela. Tutup pratinjau sebelum memasang.

## Memasang ke dock

Keluar dari Edit Mode. Periksa target sebelum menerapkan.

```bash
./install.sh --check
./install.sh --dry-run
```

Tanpa argumen skrip hanya memeriksa. Jika D-Bus tidak bisa diakses, laporan memakai konfigurasi terakhir yang tersimpan. Pemasangan memerlukan sesi Plasma aktif dengan satu panel bawah berisi Kickoff dan Icons-only Task Manager. Panel atas, wallpaper, tema, pintasan Meta dan urutan widget lama dipertahankan.

```bash
./install.sh --apply
```

Installer mencadangkan konfigurasi panel, memasang paket di direktori data pengguna dan menambahkan satu widget tersembunyi ke panel bawah. Widget menempatkan area klik di ikon Kickoff. Saat Edit Mode aktif, penghubung tampil sebagai H dan berhenti menangani klik. Pemasangan ulang versi yang sama memeriksa koneksi. Paket dengan perubahan lokal dilindungi. Tidak ada pemasangan dependensi otomatis atau restart Plasma.

- Klik kiri pada ikon grid membuka HeyDEar. Shift+klik dan klik kanan diteruskan ke Kickoff.
- Gunakan panah untuk memilih, Enter untuk membuka, Tab untuk berpindah kontrol dan Esc untuk kembali. Saat mengetik, panah kiri dan kanan menggerakkan kursor.
- Antarmuka HeyDEar Launcher menggunakan bahasa Inggris secara default. Nama aplikasi dan kategori bersumber dari locale KDE.
- Dropdown memakai panah atas/bawah atau Tab. Tekan Enter atau Spasi untuk memilih, Esc untuk kembali.

## Membatalkan

```bash
./uninstall.sh
```

Skrip menghapus penghubung dan paket lokal yang cocok dengan sumber. Kickoff yang lama tetap terpasang sehingga tidak perlu memulihkan seluruh desktop. Jika paket lokal sudah diubah, berkasnya dipertahankan. Gunakan `./backup.sh` untuk membuat salinan manual. Cadangan tersimpan di `${XDG_STATE_HOME:-$HOME/.local/state}/heydear/launcher/` dalam direktori per waktu dengan akses privat. Hindari membagikan isinya karena mencakup konfigurasi panel.

## Dependensi dan pengaturan

Modul blur lokal dibangun oleh `scripts/build-blur.sh` menggunakan g++, pkg-config, Qt 6 moc, Qt6Quick dan KF6WindowSystem. Kode ada di `native/launcherblur.cpp`. Bila biner belum tersedia, installer membangunnya saat apply. Plugin yang sama memuat pemeriksa paket dari `native/packageremoval.h` ketika pengguna memilih Uninstall. Jendela preview tidak meminta blur.

Target pengujian CachyOS, Plasma Workspace dan Desktop 6.8.4, KWin 6.8.4, Qt 6.12.1, KRunner 6.33.0. Memerlukan Bash, Python 3, pacman, qdbus6, kpackagetool6, Qt Quick Controls Basic, Qt SVG, Kirigami, Plasma Core, Plasmoid, modul privat Kicker dan Sessions. Pratinjau memakai `/usr/lib/qt6/bin/qml`. Tes tambahan memakai PySide6, Node.js dan qmllint.

Berkas QML berada di [contents/ui](plasmoids/io.github.heyrm.launcher/contents/ui/).

- `Gallery.qml` menyimpan pilihan favorit dalam `General/favoriteIds` pada konfigurasi widget, terpisah dari favorit Kickoff. Daftar kosong tetap kosong. Enam ID bawaan berlaku saat belum ada pilihan. Riwayat menampilkan satu folder terbaru bila ada, lalu dokumen hingga dua entri. KActivities yang kosong atau dinonaktifkan menghasilkan pesan riwayat kosong.
- `LauncherView.qml` mengatur ukuran, warna kaca, grid dan kontrol. Dropdown memakai `SessionButton.qml` dan `PowerMenu.qml`. Panel kaca berukuran 644 × 395 atau 644 × 686 piksel logis jika ruang mencukupi. `Entry.qml`, `FilterBox.qml` dan `FooterButton.qml` berisi komponen tampilan.
- `LauncherPopup.qml` memakai PlasmaCore.Dialog tanpa bingkai tema. Transparansi dibuat di QML. Modul PopupBlur memanggil KWindowEffects pada jendela menu dengan wilayah sudut membulat dalam piksel logis. Hasil blur mengikuti efek compositor yang tersedia. Efek global tidak diubah.
- `main.qml` menemukan Kickoff pada GridLayout panel. `DockBridge.qml` meneruskan klik dan memuat popup saat dibutuhkan. Saat dibuka dari dock, pusat menu mengikuti pusat jendela dock. Pada dock yang dipindah ke tepi kiri atau kanan, menu ikut bergeser.

Role favoriteId Kicker, metode hasLauncher/addLauncher/removeLauncher pada Task Manager, struktur internal panel, modul privat Kicker dan Sessions serta PlasmaShell.evaluateScript sensitif terhadap perubahan versi Plasma. Penghubung dibatasi pada seri 6.8. KRunner hanya mengembalikan hasil dari penyedia yang aktif. Pencarian file bergantung pada konfigurasi indeks dan kebijakan privasi pengguna.

## Jika ada masalah

- Jika akses D-Bus gagal, jalankan dari Konsole dalam sesi KDE yang sama. Periksa `./install.sh --dry-run`. Installer menolak penerapan saat sesi tidak bisa diperiksa.
- Jika koneksi penghubung tidak terkonfirmasi, keluar dari Edit Mode dan ulangi dry-run. Installer berusaha melepaskan widget yang baru dibuat jika pengecekan awal gagal. Gunakan `./uninstall.sh` bila masih tercantum.
- Jika paket telah berubah, simpan perubahanmu lebih dulu. Lepas versi lama sebelum mengedit sumber untuk instalasi baru. Kode QML lama bisa tersimpan dalam cache sampai login berikutnya.
- Jika kotak masih terlihat setelah login ulang, cek pesan modul dengan `journalctl --user -b -u plasma-plasmashell.service | grep -iE "heyrm|PopupBlur"`. Hindari menonaktifkan efek global untuk mengatasi satu popup.

Lihat [hasil pengujian dan langkah verifikasi langsung](docs/testing.md). Lisensi GPL-3.0-or-later.
