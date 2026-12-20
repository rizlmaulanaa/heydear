"""Translate complete installer messages. Preserve identifiers, paths and system diagnostics."""
import re
import configparser
import os
from pathlib import Path


def saved_language():
    config = configparser.ConfigParser(interpolation=None)
    try:
        config.read(Path(os.getenv("XDG_CONFIG_HOME") or Path.home()/".config") / "heydear.ini")
        if config.get("UI", "language", fallback="en") == "id":
            return "id"
    except (configparser.Error, UnicodeError):
        pass
    return "en"

# Each {} is a runtime value from a module. Both installers and the
# lifecycle controller can emit messages in their original language.
MESSAGES = [
    ("HeyDEar Top Bar {} • language settings now use heydear.ini.", "HeyDEar Top Bar {} • pengaturan bahasa memakai heydear.ini."),
    ("Update {} → {}. Back up the package and use heydear.ini for language settings.", "Pembaruan {} → {}. Cadangkan paket dan gunakan heydear.ini untuk bahasa."),
    ("HeyDEar Top Bar {} • new name, same widget ID.", "HeyDEar Top Bar {} • nama baru, ID widget tetap."),
    ("Update {} → {}. Back up the package before renaming it to HeyDEar.", "Pembaruan {} → {}. Cadangkan paket sebelum mengganti nama menjadi HeyDEar."),
    ("No active Plasma Shell service.", "Layanan Plasma Shell tidak aktif."),
    ("Activate a HeyDEar module first.", "Aktifkan salah satu modul HeyDEar terlebih dahulu."),
    ("Connect the widget first.", "Hubungkan widget lebih dahulu."),
    ("The desktop and panels will briefly disappear. Applications will stay open.", "Desktop dan panel akan hilang sebentar. Aplikasi tetap terbuka."),
    ("Back up panel settings and restart Plasma Shell? Type yes to continue [no]", "Cadangkan pengaturan panel dan mulai ulang Plasma Shell? Ketik ya untuk melanjutkan [tidak]"),
    ("Canceled. Plasma Shell was not restarted.", "Dibatalkan. Plasma Shell tidak dimulai ulang."),
    ("Plasma reloaded. Previously active widgets are connected.", "Plasma dimuat ulang. Widget yang sebelumnya aktif sudah terhubung."),
    ("Could not verify all widgets after reload. Refresh Control Center.", "Belum bisa memverifikasi semua widget setelah muat ulang. Segarkan Pusat Kontrol."),
    ("This module does not support package updates.", "Modul ini belum mendukung pembaruan paket."),
    ("Interrupted.", "Dihentikan."),
    ("Updates available • {}", "Pembaruan tersedia • {}"),
    ("Select Update in Control Center first. Reloading Plasma only reads installed packages.", "Pilih Perbarui di Control Center terlebih dahulu. Muat ulang Plasma hanya membaca paket yang sudah terpasang."),
    ("Update {} → {}. Back up the package and add app context menus.", "Pembaruan {} → {}. Cadangkan paket dan tambahkan menu klik kanan aplikasi."),
    ("Update {} → {}. Back up the package and connect the same launcher to the Top Bar logo.", "Pembaruan {} → {}. Cadangkan paket dan hubungkan menu yang sama ke logo Top Bar."),
    ("HeyDEar {} • the Top Bar logo opens HeyDEar Launcher when active.", "HeyDEar {} • logo Top Bar membuka HeyDEar Launcher jika aktif."),
    ("Installed version {}", "Versi terpasang {}"),
    ("Calendar and tray popup cache {}", "Cache popup kalender dan tray {}"),
    ("Old control cache detected.", "Cache kontrol lama terdeteksi."),
    ("No old control cache detected.", "Tidak terdeteksi cache kontrol lama."),
    ("Old blur cache detected. Workspace corners may appear square.", "Cache blur lama terdeteksi. Sudut workspace bisa terlihat kotak."),
    ("The blur cache contains the corner fix.", "Cache berisi perbaikan sudut blur."),
    ("Could not verify the blur cache.", "Cache blur belum bisa diperiksa."),
    ("Glass settings saved.", "Pengaturan kaca tersimpan."),
    ("HeyDEar widget detected. The cache includes separate calendar and tray opacity.", "Widget HeyDEar terdeteksi. Cache memuat opasitas terpisah untuk kalender dan tray."),
    ("Widget detected. Cache unverified. Check the calendar and tray.", "Widget terdeteksi. Cache belum dapat diverifikasi. Periksa kalender dan tray."),
    ("Widget missing after restart. Check the top panel in Plasma.", "Widget belum terdeteksi setelah restart. Cek panel atas di Plasma."),
    ("No active HeyDEar widget on the top panel.", "Widget HeyDEar yang aktif tidak ditemukan di panel atas."),
    ("HeyDEar Dock is disconnected. Exit Edit Mode or use ./preview.sh.", "HeyDEar Dock belum terhubung. Tutup Edit Mode atau gunakan ./preview.sh."),
    ("--offline is only available for restore", "--offline hanya tersedia untuk restore"),
    ("Emergency recovery of panel {} from {}", "Pemulihan darurat panel {} dari {}"),
    ("Top panel restored. Sign in again.", "Konfigurasi atas dipulihkan. Silakan login kembali."),
    ("Emergency mode requires a TTY after logging out of Plasma.", "Mode darurat hanya dari TTY setelah logout Plasma."),
    ("Could not verify plasmashell has stopped.", "Tidak dapat memastikan plasmashell sudah berhenti."),
    ("Use the original pre-installation backup for this panel.", "Gunakan backup asli sebelum pemasangan untuk panel yang sama."),
    ("Different tray ID. Recovery canceled.", "ID tray berbeda, pemulihan dibatalkan."),
    ("More than one HeyDEar widget found.", "Ada lebih dari satu widget HeyDEar."),
    ("Unexpected file type {}", "File tidak reguler {}"),
    ("Unexpected tray layout for Plasma 6.8", "Struktur tray berbeda dari Plasma 6.8"),
    ("Panel Colorizer (optional) available", "Panel Colorizer (opsional) tersedia"),
    ("Panel Colorizer (optional) unavailable", "Panel Colorizer (opsional) tidak ada"),
    ("Panel Colorizer blur module available", "Modul blur Panel Colorizer tersedia"),
    ("Panel Colorizer blur unavailable. Using glass without a custom mask.", "Modul blur Panel Colorizer tidak ditemukan, gunakan kaca tanpa mask khusus"),
    ("D-Bus unavailable. Reading saved settings only. {}", "D-Bus tidak tersedia, inspeksi hanya dari disk. {}"),
    ("D-Bus unavailable. Reading configuration files only. {}", "D-Bus tidak tersedia, hanya membaca berkas konfigurasi. {}"),
    ("Panels in the active Plasma session", "Panel dari sesi Plasma"),
    ("Top panel {} → {} px, islands {} px, font {}.", "Panel atas {} → {} px, pulau {} px, font {}."),
    ("Profile opacity {}. Right-click the clock to adjust each island. Saved settings take priority.",
     "Opasitas profil {}. Klik kanan jam untuk mengatur tiap pulau. Preferensi tersimpan tetap diutamakan."),
    ("Reuse Kickoff, calendar and tray. Hide weather. Network speed {}", "Gunakan ulang Kickoff, kalender, tray. Cuaca disembunyikan. Netspeed {}"),
    ("Always visible {} (battery only on supported devices)", "Ikon tetap {} (baterai mengikuti perangkat)"),
    ("Update the HeyDEar widget.", "Perbarui widget HeyDEar."),
    ("Add one HeyDEar widget.", "Tambah satu widget HeyDEar."),
    ("Show up to three desktop numbers. Keep the KWin desktop count.", "Maksimal tiga nomor terlihat. Jumlah desktop KWin tidak diubah."),
    ("No changes made. Applying requires access to a Plasma session.", "Tanpa perubahan. Apply memerlukan sesi Plasma yang bisa diakses."),
    ("No changes made. Ready to apply.", "Tanpa perubahan. Apply tersedia."),
    ("Check complete. No changes made.", "Pemeriksaan selesai. Belum ada perubahan."),
    ("Target dock {} • use the existing widget", "Target dock {} • gunakan widget yang ada"),
    ("Target dock {} • add one hidden bridge widget", "Target dock {} • tambah satu widget penghubung tersembunyi"),
    ("Default 62% • radius 16 px • blur when supported • teal accent", "Default 62% • radius 16 px • blur aktif jika didukung • aksen toska"),
    ("Midnight Glass, divider and window indicators. Keep panel size and visibility.", "Kaca Midnight, pemisah dan indikator jendela. Ukuran dan visibilitas panel tetap."),
    ("Keep pins, HeyDEar Launcher, Kickoff and the top panel. No restart or logout.", "Pin, HeyDEar Launcher, Kickoff dan panel atas tetap. Tanpa restart atau logout."),
    ("Left click → HeyDEar Launcher. Shift + click → Kickoff. Keep shortcuts and the top panel.", "Klik kiri → HeyDEar Launcher. Shift+klik → Kickoff. Pintasan dan panel atas tetap."),
    ("Update {} → {}. Back up the package and add language selection.", "Pembaruan {} → {}. Cadangkan paket dan tambahkan pilihan bahasa."),
    ("HeyDEar {} • language selection and click outside to cancel.", "HeyDEar {} • pilihan bahasa dan pembatalan pengaturan saat klik di luar."),
    ("Local package only. Keep the panel configuration and glass settings.", "Hanya paket lokal. Konfigurasi panel dan preferensi kaca dipertahankan."),
    ("No changes made. Run ./update.sh --apply in Konsole.", "Tanpa perubahan. Gunakan ./update.sh --apply dari Konsole."),
    ("Back up and update the local package to {}.", "Cadangkan dan perbarui paket lokal ke {}."),
    ("Backup {}", "Cadangan {}"),
    ("Private backup in {}", "Cadangan privat di {}"),
    ("Package updated. Use ./reload.sh to load the new code without logging out.", "Paket diperbarui. Gunakan ./reload.sh untuk memuat kode baru tanpa logout."),
    ("Plasma verified the top panel and the inventory of other panels.", "Panel atas dan inventaris panel lain terverifikasi melalui Plasma."),
    ("HeyDEar is inactive. No changes made.", "HeyDEar tidak aktif. Tidak ada perubahan."),
    ("Restore the top panel from {} at height {}", "Pulihkan panel atas dari {} tinggi {}"),
    ("Other panels are unchanged. Plasma Shell will keep running.", "Panel lain tetap. Plasma Shell tidak akan direstart."),
    ("Activation failed. Attempting to restore the top panel from {}", "Aktivasi gagal. Mencoba memulihkan panel atas dari {}"),
    ("Kept the locally edited package.", "Paket lokal telah diedit dan dipertahankan."),
    ("The local package differs. Its files were kept.", "Paket lokal berbeda, berkasnya tetap disimpan."),
    ("HeyDEar Dock is already connected.", "HeyDEar Dock sudah terhubung."),
    ("HeyDEar Dock connected. Use ./glass.sh to adjust its appearance.", "HeyDEar Dock terhubung. Gunakan ./glass.sh untuk mengatur tampilannya."),
    ("HeyDEar Dock disabled. Kickoff remains available.", "HeyDEar Dock dinonaktifkan. Kickoff tetap tersedia."),
    ("Package updated to {}. Sign out and back in to load the new QML.", "Paket diperbarui ke {}. Logout dan login kembali untuk memuat QML baru."),
    ("Launcher is already connected.", "Launcher sudah terhubung."),
    ("Widget connected. Click the app grid in the dock.", "Widget terhubung. Coba klik ikon grid di dock."),
    ("HeyDEar Launcher disabled. Kickoff remains available.", "HeyDEar Launcher dinonaktifkan. Kickoff tetap tersedia."),
    ("{} uninstalled. Install is available from Overview.", "{} dihapus. Anda dapat memasangnya kembali dari Ringkasan."),
    ("{} is active.", "{} aktif."),
    ("Previous appearance restored.", "Tampilan sebelumnya dipulihkan."),
    ("Restoring the previous state…", "Memulihkan status sebelumnya…"),
    ("This backup does not belong to the selected top panel.", "Cadangan ini bukan milik panel atas yang dipilih."),
    ("Panel or widget changed during activation.", "Panel atau widget berubah selama aktivasi."),
    ("Plasma did not confirm the switch. Exit Edit Mode and refresh.", "Plasma belum mengonfirmasi perubahan. Keluar dari mode edit dan segarkan."),
    ("Widget is not ready. Refresh and check setup.", "Widget belum siap. Segarkan lalu periksa sistem."),
    ("The selected panel changed. Refresh and try again.", "Panel yang dipilih berubah. Segarkan dan coba lagi."),
    ("Invalid top bar profile.", "Profil Top Bar tidak valid."),
    ("Widget state could not be verified.", "Status widget gagal diverifikasi."),
    ("Invalid appearance preferences.", "Pengaturan tampilan tidak valid."),
    ("Top Bar changed.", "Top Bar berubah."), ("Dock changed.", "Dock berubah."),
    ("Module installed, but Plasma did not confirm the appearance settings.", "Modul terpasang. Plasma belum mengonfirmasi pengaturan tampilan."),
    ("Settings changed. Refresh and try again.", "Pengaturan berubah. Segarkan dan coba lagi."),
    ("Exit Plasma Edit Mode before changing modules.", "Keluar dari mode edit Plasma sebelum mengubah modul."),
    ("Multiple widgets detected. Check setup first.", "Beberapa widget terdeteksi. Periksa sistem terlebih dahulu."),
    ("Saved appearance is invalid. Uncheck Restore and retry.", "Tampilan tersimpan tidak valid. Hapus centang pemulihan lalu coba lagi."),
    ("The module command did not complete.", "Perintah modul gagal diselesaikan."),
    ("Plasma still reports a widget on this panel.", "Plasma masih mendeteksi widget pada panel ini."),
    ("Widget detached. The local package was retained. Check the output above.", "Widget dilepas. Paket lokal dipertahankan. Periksa laporan di atas."),
    ("Refresh to check the module connection.", "Segarkan untuk memeriksa koneksi modul."),
    ("Another module operation is already in progress.", "Operasi modul lain sedang berlangsung."),
    ("Plasma returned no inventory", "Plasma tidak mengembalikan daftar widget"),
    ("Missing executable {}", "Tidak ditemukan {}"),
    ("Missing Qt module {}", "Modul Qt kurang {}"),
    ("Missing {}", "Kurang {}"),
    ("Widget unavailable {}", "Widget tidak tersedia {}"),
    ("This adapter targets Plasma 6.8.x.", "Adapter ini menargetkan Plasma 6.8.x."),
    ("This integration targets Plasma 6.8.x.", "Target integrasi Plasma 6.8.x."),
    ("Expected exactly one top panel.", "Perlu tepat satu panel atas agar target tidak ambigu."),
    ("The top panel requires Kickoff, Digital Clock and System Tray.", "Perlu Kickoff, Digital Clock dan System Tray di panel atas."),
    ("Extra or duplicate widgets on the top panel. Check its layout before installing.", "Widget tambahan atau ganda di panel atas. Periksa layout sebelum pemasangan."),
    ("The top panel must be active with floating disabled.", "Panel atas harus aktif dan tidak floating."),
    ("Set the top panel to Always Visible.", "Gunakan panel atas Always Visible."),
    ("The dock needs one Kickoff and one Icons-only Task Manager.", "Dock perlu satu Kickoff dan Icons-only Task Manager."),
    ("Panel Colorizer is on this dock. Check for conflicting glass layers.", "Ada widget Panel Colorizer pada dock yang sama. Cek konflik lapisan kaca."),
    ("Expected exactly one bottom dock.", "Dock bawah tidak unik."),
    ("More than one HeyDEar Dock found.", "Ada lebih dari satu HeyDEar Dock."),
    ("More than one HeyDEar Launcher found.", "Ada lebih dari satu HeyDEar Launcher."),
    ("HeyDEar Dock already exists on another panel.", "HeyDEar Dock sudah ada pada panel lain."),
    ("Launcher already exists on another panel.", "Launcher sudah ada pada panel lain."),
    ("The dock is inactive.", "Dock tidak aktif."),
    ("The dock is no longer available.", "Dock tidak lagi tersedia."),
    ("Run from Konsole in a Plasma Wayland session.", "Jalankan dari Konsole di sesi Plasma Wayland."),
    ("Exit Plasma Edit Mode first.", "Tutup mode edit Plasma terlebih dahulu."),
    ("The saved panel differs from the active one.", "Panel di disk berbeda dari sesi aktif."),
    ("The active panel controller was not found.", "Pengendali panel aktif tidak ditemukan."),
    ("Use ./install.sh for the first installation.", "Gunakan ./install.sh untuk pemasangan awal."),
    ("Initial backup not found.", "Backup awal tidak ditemukan."),
    ("No live session data in the snapshot. Use the initial backup.", "Snapshot tanpa data sesi aktif. Gunakan backup awal."),
    ("Backup integrity check failed for {}", "Backup tidak utuh {}"),
    ("This backup belongs to a different panel", "Backup bukan untuk panel ini"),
    ("Package backup verification failed.", "Cadangan paket gagal diverifikasi."),
    ("The installed package has been edited. It will be kept.", "Paket terpasang telah diubah, tidak menimpanya."),
    ("The installed package differs from the source. It will be kept.", "Paket terpasang berbeda dari sumber. Tidak menimpanya."),
    ("Unexpected package directory. Update canceled.", "Direktori paket tidak reguler, pembaruan dibatalkan."),
    ("The package is not a regular local directory.", "Paket bukan direktori lokal biasa."),
    ("The package contains a symbolic link.", "Paket berisi tautan simbolis."),
    ("The package version changed. Check again.", "Versi paket berubah. Periksa ulang."),
    ("The local package differs. It will be kept.", "Paket lokal berbeda. Tidak ditimpa."),
    ("The local package differs and will be kept.", "Paket lokal berbeda, tidak ditimpa."),
    ("Check the active local package.", "Periksa paket lokal yang sedang aktif."),
    ("The widget is still in use.", "Widget masih digunakan."),
    ("The widget list or another panel changed during this operation.", "Daftar widget atau panel lain berubah selama transaksi."),
    ("Unexpected top panel state", "Hasil panel atas tidak sesuai"),
    ("No confirmation from QML. Check the plasmashell log.", "Tidak ada konfirmasi QML. Periksa log plasmashell."),
    ("Plasma returned no result. Check evaluateScript access.", "Plasma tidak mengembalikan hasil. Periksa akses evaluateScript."),
    ("Plasma returned no panel status.", "Plasma tidak mengembalikan status panel."),
    ("Plasma did not confirm the change. Exit Edit Mode and run --dry-run.", "Plasma belum mengonfirmasi perubahan. Tutup Edit Mode dan cek --dry-run."),
    ("Plasma did not confirm the new appearance. Reopen the editor.", "Plasma belum mengonfirmasi tampilan baru. Buka kembali editor."),
    ("Plasma did not confirm saved values. Check settings after signing in again.", "Plasma belum mengonfirmasi nilai yang disimpan. Periksa pengaturan setelah login ulang."),
    ("The dock changed. Reopen the editor.", "Dock berubah. Tutup lalu buka kembali editor."),
    ("Invalid or missing configuration keys", "Kunci konfigurasi tidak lengkap atau asing"),
    ("Opacity must be between 0 and 1", "opacity harus 0–1"),
    ("Use true or false", "Gunakan true atau false"),
    ("The dimensions do not fit", "Dimensi tidak muat"),
    ("Use dots or numbers", "Gunakan dots atau numbers"),
    ("Check {}", "Periksa {}"),
    ("Target changed", "Target berubah"),
    ("The tray was not restored", "Tray belum dipulihkan"),
    ("Widget failed to load", "Widget gagal dimuat"),
    ("Failed to load the package", "Gagal memuat paket"),
    ("Widget list changed. Run the dry run again", "Daftar widget berubah, ulangi dry-run"),
    ("Dock changed. Check again", "Dock berubah, ulangi pemeriksaan"),
    ("Top panel changed", "Panel atas berubah"),
    ("Widget mismatch", "Widget tidak cocok"),
    ("Action not applicable", "Aksi tidak berlaku"),
    ("Invalid action", "Aksi tidak valid"),
]


def patterns(target):
    for pair in sorted(MESSAGES, key=lambda row: -len(row[1-target])):
        source = pair[1-target]
        yield re.compile("(.+?)".join(map(re.escape, source.split("{}")))), pair[target]


RULES = {lang: list(patterns(index)) for index, lang in enumerate(("en", "id"))}


def line(text, lang):
    for prefix in ("HeyDEar — ", "Heyrm — "):
        if text.startswith(prefix):
            return "HeyDEar — " + line(text[len(prefix):], lang)
    if lang == "id":
        if text.startswith("Cache popup kalender dan tray "):
            status = {"current":"terkini", "unknown":"belum diketahui", "old":"lama"}
            name, value = text.rsplit(" ", 1)
            return name + " " + status.get(value, value)
        if text.startswith("Gunakan ulang Kickoff,"):
            return text.replace("Netspeed False", "Kecepatan jaringan nonaktif").replace("Netspeed True", "Kecepatan jaringan aktif")
    panel = re.fullmatch(r"(top|bottom) (#?\d+) (.+)", text)
    if panel:
        edge, number, body = panel.groups()
        if lang == "id":
            edge = {"top": "Atas", "bottom": "Bawah"}[edge]
        elif body.startswith("layar "):
            body = "screen " + body[6:]
        return f"{edge} {number} {body}"
    widget = re.fullmatch(r"Target dock (\d+) • \{'id': (\d+), 'type': '([\w.-]+)'\}", text)
    if widget:
        return "Target dock {} • #{} {}".format(*widget.groups())
    for pattern, translated in RULES[lang]:
        match = pattern.fullmatch(text)
        if match:
            return translated.format(*match.groups())
    return text


def report(text, lang=None):
    lang = lang or saved_language()
    return "\n".join(line(row, lang) for row in text.splitlines())


def log(*values, **options):
    print(report(" ".join(map(str, values))), **options)
