# Konfigurasi Midnight Glass

Edit `config/midnight.json` atau salin menjadi profil lain. Nilai piksel memakai koordinat logis Qt. Uji profil sebelum menerapkannya dari direktori proyek.

```bash
cp config/midnight.json config/pribadi.json
./install.sh --dry-run --config config/pribadi.json
./install.sh --apply --config config/pribadi.json
```

| Kunci | Default | Fungsi |
|---|---|---|
| panelHeight | 42 | Tinggi panel dan area yang dicadangkan Plasma, 32–96 |
| islandHeight | 32 | Tinggi pulau, 28–64 |
| top / margin | 6 / 12 | Jarak atas dan kedua tepi layar |
| padding / spacing | 12 / 8 | Ruang dalam dan jarak antar elemen |
| radius | 16 | Jari-jari sudut, dibatasi setengah tinggi |
| iconSize | 16 | Ukuran logo dan simbol jam. Ikon tray mengikuti Plasma, biasanya 22 |
| background / opacity | #111629 / 0.42 | Warna RGB enam digit dan opasitas 0–1 |
| primary / secondary | #F1F5FF / #A4AEC5 | Teks dan detail sekunder |
| activeColor / accent | #168BFF / #00D4D8 | Workspace aktif dan garis fokus |
| workspaceStyle | numbers | `numbers` atau `dots` |
| font / pointSize | Inter / 9 | Medium, 8–18 pt. Pengganti lokal diperiksa saat apply |
| dateFormat | ddd, d MMM | Pola tanggal Qt untuk id_ID. String kosong menyembunyikan tanggal |
| clockFormat | HH:mm | Gunakan HH:mm:ss untuk detik. Zona waktu mengikuti sistem |
| blur | true | Meminta mask blur lewat modul Panel Colorizer |
| networkSpeed | false | Tampilkan widget Netspeed yang sudah ada di kiri ikon tray |
| visibleTray | daftar ID | Item yang dipaksa terlihat, tanpa mengubah daftar plugin aktif |

`top + islandHeight` harus muat di panel. Font dan ikon juga diperiksa. KWin menentukan jumlah desktop. Bar menampilkan maksimal tiga nomor. Desktop 1–3 menampilkan `01 02 03`, desktop 4 menampilkan `02 03 04`, lalu desktop 5 menampilkan `03 04 05`. Scroll pada pulau kiri atau gunakan pintasan KDE untuk maju melewati rentang yang terlihat. Bila KWin hanya punya satu atau dua desktop, bar hanya menampilkan nomor yang tersedia. Untuk menambah desktop, cari “Virtual Desktops” di System Settings KDE. Jika ruang layar berkurang, bar dapat menyembunyikan tanggal dan mengurangi jumlah tombol. Jika tiga pulau tetap tidak muat, tata letak native muncul kembali. Posisi jam dihitung dari setengah lebar panel penuh. Margin dan ukuran tray tidak menggesernya.

## Tampilan kaca

Klik kanan jam, atau tekan Shift+F10 saat fokus ada di jam. Pratinjau berubah saat slider digeser. Perubahan opasitas hanya memengaruhi latar kaca, bayangan dan garis tepi. Angka, teks dan ikon tetap terbaca dengan opasitas penuh. Pada 0%, warna latar, bayangan dan garis tepi hilang. Matikan juga blur untuk latar sepenuhnya transparan.

- **Bening 22%**, **Sedang 42%** dan **Pekat 78%** menerapkan opasitas pada ketiga pulau sekaligus tanpa mengganti pilihan blur.
- **Opasitas popup** mengatur latar **Kalender** dan **Tray** dari 0 sampai 100%. Keduanya dimulai dari 88%, termasuk saat memperbarui versi lama. Coba 90–95% untuk latar lebih gelap. Preset dan **Samakan pulau** mempertahankan nilai kedua slider popup.
- **Samakan pulau** menghubungkan ketiga slider dan sakelar pulau. Saat diaktifkan kembali, semua pulau mengikuti nilai workspace.
- **Simpan** menyimpan preferensi lokal di `General/glassJson` milik applet, terpisah dari profil. Menjalankan installer kembali mempertahankannya. **Reset** lalu **Simpan** menghapus preferensi lokal dan mengikuti nilai `opacity` dan `blur` profil untuk pulau. Kedua popup kembali ke 88%. Jika batal, tutup, atau tekan Escape, pratinjau dibuang.
- Sakelar **Blur** menentukan area yang diminta ke compositor. [API KWindowEffects KDE](https://api.kde.org/kwindoweffects.html) mendukung daerah blur dan status aktifnya. Kekuatan blur merupakan pengaturan efek KWin. Gunakan **Buka efek desktop KDE** lalu pengaturan Better Blur DX jika ingin mengubah kekuatan secara global. Simpan dulu perubahan lokal sebelum pindah ke jendela lain. Proyek ini tidak menulis konfigurasi efek global.
- Warna akhir dipengaruhi wallpaper dan compositor. Bila modul Panel Colorizer tidak tersedia, slider tetap bekerja. Aturan paksa blur pada plasmashell di Better Blur DX dapat mengesampingkan area yang diminta.

## Tray

Konfigurasi awal memprioritaskan `org.kde.plasma.notifications`, `org.kde.plasma.networkmanagement`, `org.kde.plasma.volume` dan `org.kde.plasma.battery`. Item baterai pindah ke popup saat model daya tidak mendeteksi baterai sistem. Kontrol profil daya tetap tersedia. Untuk memaksa Bluetooth, clipboard atau media terlihat, tambahkan ID berikut ke array JSON.

- `org.kde.plasma.bluetooth`
- `org.kde.plasma.clipboard`
- `org.kde.plasma.mediacontroller`

Hanya plugin aktif yang memiliki indikator. ID aplikasi StatusNotifier juga boleh digunakan. Tray native mengatur urutan, ukuran, ikon mute, koneksi, pengisian daya, menu konteks, dan akses popup. Aplikasi baru dan peringatan penting bisa terlihat otomatis. Item di `extraItems` tidak dihapus. Pengendali mengatur ulang visibilitas dari profil ketika dimuat, profil diterapkan atau baterai berubah. Ubah profil untuk pengaturan yang ingin dipertahankan.

## Teknis

[API scripting Plasma](https://develop.kde.org/docs/plasma/scripting/api/) dipakai untuk menemukan panel, memilih widget, menulis konfigurasi dan mengubah tinggi. Tidak ada ID pengguna di kode. Instalasi menyimpan profil terpilih dan nilai awal tray dalam konfigurasi plasmoid. Setiap apply memiliki token yang dikonfirmasi QML setelah layout muat. Pemeriksaan ini tidak menguji klik atau hasil render compositor.

- `Desktops.qml` menggunakan `org.kde.taskmanager.VirtualDesktopInfo`. KWin memberi ID, desktop aktif, nama dan navigasi wrap. Untuk berpindah, Properties.Set menulis properti `current` di `/VirtualDesktopManager` sesuai `/usr/share/dbus-1/interfaces/org.kde.KWin.VirtualDesktopManager.xml`. Tidak ada shell polling. Targetnya mode desktop global KWin, bukan workspace independen per monitor.
- `Surface.qml` memakai `org.kde.plasma.clock.Clock` dan bahasa HeyDEar untuk ringkasan. Klik membuka kalender native melalui `expanded`. Ringkasan Kickoff serta jam asli diposisikan di bawah kontrol baru dengan opasitas nol. Konfigurasi launcher tidak diubah.
- Saat logo diklik, `LauncherLink` pada plugin Qt Quick Top Bar memeriksa anak langsung `contentItem` jendela Qt Quick pada layar yang sama di proses plasmashell. `DockBridge.qml` hanya menyediakan `io.github.heyrm.launcher.bridge.v1` saat terhubung. Metode `toggleFromTop` memakai posisi tombol untuk membuka menu yang sama. Pencarian berlangsung saat klik, tanpa ID panel, proses latar atau penyalinan kode launcher. Jika versi tidak kompatibel, plugin tidak tersedia, atau launcher tidak aktif, logo tetap membuka Kickoff.
- `NativeSlot.qml`, `main.qml` dan `Background.qml` bergantung pada implementasi Plasma 6.8. Struktur GridLayout, AppletContainer, anchors.fill, containment.parent, panelMask, frame SVG dan `org.kde.plasma.private.battery` dapat berubah. Binding sementara dilepas saat mode edit dimulai atau widget dinonaktifkan. Pengaturan panel tersimpan tetap dikelola Plasma.
- Netspeed 3.1 adalah widget lama yang memanggil executable untuk mengambil data. Saat disembunyikan, pengendali berusaha mengosongkan `connectedSources` dari sumber yang ditemukan. Versi atau struktur lain bisa tetap melakukan polling. Mengaktifkannya memulihkan mekanisme aslinya. HeyDEar sendiri tidak menjalankan perintah periodik.
- Mask tiga bentuk memakai API internal `org.kde.plasma.panelcolorizer 1.0`. Tanpa modul ini, pengendali menggunakan NoBackground. Better Blur DX dapat memaksa blur seluruh panel di luar kendali widget. Tidak ada pengaturan KWin yang diubah.
- `presets/HeyDEar Midnight Glass/settings.json` adalah palet alternatif untuk Panel Colorizer 8.3 mandiri. Warna dan bentuknya mengikuti profil, tanpa penempatan workspace atau centering. Installer **tidak** mengaktifkan applet Panel Colorizer kedua. Hindari memakai dua pengendali pada panel yang sama. Jalankan `python3 scripts/preset.py` untuk membuat ulang preset dari schema Default lokal.

Setelah upgrade Plasma, periksa ulang versi dan struktur panel. Installer otomatis menargetkan seri 6.8. Gunakan pemulihan darurat bila versi berubah dan skrip live tidak kompatibel lagi.

## Kaca popup bawaan Plasma 6.8

Di `General/glassJson`, `popupOpacity` berisi dua persentase bulat dalam urutan kalender dan tray. Jika satu nilai hilang atau tidak valid, hanya nilai tersebut yang kembali ke 88%. `NativePopups.qml` tetap memakai sakelar blur Jam untuk kalender dan Tray untuk jendela Status and Notifications, termasuk halaman jaringan, volume dan riwayat notifikasi. Warna mengikuti `background`, sudut mengikuti `radius` dan jarak memakai `top` dengan minimum 4 px. Perubahan melalui `glass.sh` berlaku sesudah Simpan.

`PopupGlass.qml` mencari `fullRepresentationItem` jam dan `hiddenLayout` tray. Hanya PlasmaCore.AppletPopup dengan nama popupWindow dan bingkai dialogs/background yang didukung. Struktur ini dan widgets/plasmoidheading bergantung pada versi Plasma. Lapisan kaca ditempatkan di belakang konten. Binding sementara menyembunyikan gambar bawaan dan dipulihkan saat pengendali dilepas. Jika modul atau struktur popup tidak dikenali, widget tetap menggunakan latar KDE.

Modul `native/popupeffects.cpp` membatasi KWindowEffects ke sudut membulat dalam koordinat logis. Better Blur DX 2.6.0 pada mesin target memaksa blur plasmashell tanpa permintaan eksplisit. Saat blur dimatikan, wilayah permintaan berada di luar area jendela agar hasil irisan kosong. Wilayah kosong yang dikirim langsung ke API berarti seluruh jendela. KWin menentukan hasil visual akhir. Tidak ada perubahan pada kwinrc, tema atau pengaturan efek global.
