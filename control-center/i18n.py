"""HeyDEar language preference shared by the controller and standalone QML packages."""
from PySide6.QtCore import QSettings
from modules import CONFIG

prefs = QSettings(str(CONFIG / "heydear.ini"), QSettings.IniFormat)


def language():
    return "id" if prefs.value("UI/language") == "id" else "en"


def choose(code):
    prefs.setValue("UI/language", code)
    prefs.sync()
    return prefs.status() == QSettings.NoError


def tr(text):
    if language() != "id":
        return text
    key = text.strip()
    return text.replace(key, ID[key]) if key in ID else text


ID = {
    "Top Bar is unavailable.": "Top Bar tidak tersedia.",
    "Incomplete module folders skipped • {}": "Folder modul yang tidak lengkap dilewati • {}",
    "No modules found. Place a supported module folder beside control-center and reopen the app.": "Modul tidak ditemukan. Letakkan folder modul yang didukung di samping control-center lalu buka ulang aplikasi.",
    "Reload Plasma…": "Muat ulang Plasma…",
    "Confirm in Konsole to back up panel settings and restart Plasma Shell. Apps stay open.": "Konfirmasi di Konsole untuk mencadangkan pengaturan panel dan memulai ulang Plasma Shell. Aplikasi tetap terbuka.",
    "Reload unavailable. Sign out and back in to load updates.": "Muat ulang tidak tersedia. Keluar dari sesi dan masuk kembali untuk memuat pembaruan.",
    "Activate a HeyDEar module first.": "Aktifkan salah satu modul HeyDEar terlebih dahulu.",
    "Could not open Konsole. Sign out and back in to load the update.": "Konsole tidak bisa dibuka. Keluar dari sesi dan masuk kembali untuk memuat pembaruan.",
    "Package updated. Select Reload Plasma… in Overview or sign out and back in to load the update.": "Paket diperbarui. Pilih Muat ulang Plasma… di Ringkasan atau keluar dan masuk kembali untuk memuat pembaruan.",
    "HeyDEar Control Center": "Pusat Kontrol HeyDEar",
    "Control Center": "Pusat Kontrol", "Language": "Bahasa",
    "Could not save the language preference.": "Pilihan bahasa gagal disimpan.",
    "Overview": "Ringkasan", "MODULES": "MODUL", "Modules": "Modul",
    "DESKTOP STYLE": "TAMPILAN DESKTOP",
    "Back to overview": "Kembali ke ringkasan", "Back to module": "Kembali ke modul",
    "Refresh": "Segarkan", "Refresh status (F5)": "Segarkan status (F5)",
    "Checking Plasma…": "Memeriksa Plasma…", "●  Plasma connected": "●  Terhubung ke Plasma",
    "◌  Saved configuration": "◌  Konfigurasi tersimpan",
    "Reading the active KDE session.": "Membaca sesi KDE yang aktif.",
    "Live status unavailable. Showing settings on disk.": "Sesi tidak terjangkau. Menampilkan pengaturan tersimpan.",
    "Panel settings unavailable. Showing local packages.": "Pengaturan panel tidak tersedia. Menampilkan paket lokal.",
    "{} of {} installed": "{} dari {} terpasang", "{} active": "{} aktif",
    "Turn a module off to keep its settings. Open its details for more options.": "Pengaturan tetap tersimpan saat modul dinonaktifkan. Buka detail modul untuk opsi lainnya.",
    "Switches show saved values. Connect to Plasma and refresh to make changes.": "Sakelar menunjukkan status tersimpan. Hubungkan ke Plasma dan segarkan untuk membuat perubahan.",
    "Workspaces, clock and system tray": "Ruang kerja, jam, dan baki sistem",
    "App search, favorites and session controls": "Pencarian aplikasi, favorit, dan kontrol sesi",
    "Pinned apps and window indicators": "Aplikasi tersemat dan indikator jendela",
    "Enable {}": "Aktifkan {}", "Turn off {}": "Nonaktifkan {}", "Turn on {}": "Aktifkan {}",
    "Last saved state. Connect to Plasma to switch.": "Status terakhir. Hubungkan ke Plasma untuk mengubahnya.",
    "Manage {}": "Kelola {}", "Active": "Aktif", "Inactive": "Nonaktif", "Disconnected": "Terputus",
    "Installed": "Terpasang", "Not installed": "Belum terpasang", "Off (saved)": "Mati (tersimpan)",
    "On": "Aktif", "Off": "Mati", "Top": "Atas", "Bottom": "Bawah", "Other": "Lainnya",
    "Settings": "Pengaturan", "Settings preview": "Pratinjau pengaturan", "Preview": "Pratinjau",
    "Guide": "Panduan", "Check setup": "Periksa sistem", "Create backup": "Buat cadangan",
    "Back up": "Cadangkan", "Install": "Pasang", "Uninstall": "Hapus", "Reconnect": "Hubungkan ulang",
    "Update": "Perbarui", "Close": "Tutup", "Cancel": "Batal",
    "Off restores the original KDE panel and tray.": "Menonaktifkan modul mengembalikan panel dan baki asli KDE.",
    "Off restores KDE Kickoff on the dock and HeyDEar Top Bar.": "Saat modul nonaktif, dock dan HeyDEar Top Bar kembali membuka KDE Kickoff.",
    "Off restores the native KDE dock appearance.": "Saat modul nonaktif, dock kembali ke tampilan asli KDE.",
    "Your settings stay saved.": "Pengaturan Anda tetap tersimpan.",
    "Preview opens the launcher in a separate window. Selecting an app will launch it.": "Pratinjau peluncur terbuka di jendela terpisah. Aplikasi yang dipilih akan dijalankan.",
    "Current configuration": "Konfigurasi saat ini", "Saved configuration": "Konfigurasi tersimpan",
    "Manage module": "Kelola modul", "Installed version": "Versi terpasang", "Project version": "Versi proyek",
    "Unavailable": "Tidak tersedia", "Profile default": "Bawaan profil", "Target panel": "Panel tujuan",
    "Height when active": "Tinggi saat aktif", "Workspace  /  Clock  /  Tray": "Ruang kerja  /  Jam  /  Baki",
    "Calendar  /  Tray popup": "Kalender  /  Popup baki", "Opacity": "Opasitas",
    "Corner radius": "Radius sudut", "Window indicators": "Indikator jendela",
    "Click the app grid": "Klik tombol aplikasi", "Open HeyDEar Launcher": "Buka HeyDEar Launcher",
    "Open KDE Kickoff": "Buka KDE Kickoff", "Shift + click": "Shift + klik",
    "Open this app in your Plasma session to manage the panel or save changes.": "Buka aplikasi ini di sesi Plasma untuk mengelola panel atau menyimpan perubahan.",
    "Refresh in a running Plasma session.": "Segarkan di sesi Plasma yang berjalan.",
    "Connect the widget first.": "Hubungkan widget terlebih dahulu.",
    "Updating {}…": "Memperbarui {}…", "Waiting for Plasma to confirm the change.": "Menunggu konfirmasi Plasma.",
    "{} open · HeyDEar Control Center": "{} terbuka · Pusat Kontrol HeyDEar",
    "Could not switch module": "Gagal mengubah status modul", "Could not open module": "Gagal membuka modul",
    "Reading module information…": "Membaca informasi modul…",
    "Restore my previous appearance settings": "Pulihkan pengaturan tampilan sebelumnya",
    "Remove {} from the bottom panel and uninstall its matching local package.": "Lepas {} dari panel bawah dan hapus paket lokal yang sesuai.",
    "The module will back up the panel configuration before removing the widget. Locally edited package files will be kept.": "Modul akan mencadangkan konfigurasi panel sebelum melepas widget. Berkas paket yang telah disunting akan dipertahankan.",
    "Clicking the app grid will open KDE Kickoff.": "Tombol aplikasi akan membuka KDE Kickoff.",
    "The panel will use its native KDE appearance.": "Panel akan memakai tampilan asli KDE.",
    "Review these changes before continuing. The module creates a backup.": "Tinjau perubahan sebelum melanjutkan. Modul akan membuat cadangan.",
    "Remove {} from Plasma? You can install it again from Overview.": "Hapus {} dari Plasma? Anda dapat memasangnya kembali dari Ringkasan.",
    "Appearance settings are saved for reinstallation.": "Pengaturan tampilan disimpan untuk pemasangan ulang.",
    "Working…": "Memproses…", "Checking the current setup…": "Memeriksa sistem saat ini…",
    "No changes made. Select Update to continue.": "Belum ada perubahan. Pilih Perbarui untuk melanjutkan.",
    "Done.": "Selesai.", "Completed.": "Selesai.",
    "The operation failed. Check the module output below.": "Operasi gagal. Periksa laporan modul di bawah.",
    "Uninstalled. Close this window to see the Install button.": "Modul dihapus. Tutup jendela untuk melihat tombol Pasang.",
    "Saving settings…": "Menyimpan pengaturan…", "Settings saved.": "Pengaturan disimpan.",
    "Preview only. Activate the module in Plasma to save changes.": "Hanya pratinjau. Aktifkan modul di Plasma untuk menyimpan perubahan.",
    "Could not load the editor.": "Editor gagal dimuat.",
    "Right-click the clock to preview changes on the panel. Click outside or press Esc to cancel.": "Klik kanan jam untuk melihat perubahan di panel. Klik di luar atau tekan Esc untuk membatalkan.",
    "Open the grid or Top Bar logo. Right-click an app to manage favorites, Dock pins or uninstall it. Shift + click opens KDE Kickoff.": "Buka menu aplikasi dari Dock atau logo Top Bar. Klik kanan aplikasi untuk mengatur favorit, pin Dock, atau menghapus instalasi. Shift + klik membuka KDE Kickoff.",
    "Adjust the glass and window indicators here. Manage pinned apps from the dock.": "Atur kaca dan indikator jendela di sini. Kelola aplikasi tersemat dari dock.",
}
