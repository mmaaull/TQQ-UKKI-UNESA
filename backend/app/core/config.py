"""Konfigurasi dan konstanta yang digunakan oleh business logic TQQ."""

import os

APP_TITLE = "Rekap Nilai TQQ Akbar UNESA"
MODE_REKAP = "Mode Rekap Peserta & Nilai"
MODE_RAPIKAN = "Mode Rapikan Hasil Rekap"


def _parse_cors_origins(value: str) -> list[str]:
    """Parse origin CORS comma-separated dari environment deployment."""
    return [origin.strip().rstrip("/") for origin in value.split(",") if origin.strip()]


CORS_ORIGINS = _parse_cors_origins(
    os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
)

PESERTA_REQUIRED_COLUMNS = [
    "Nama", "Jenis Kelamin", "NIM", "Kelas PAI", "Program Studi",
]

NILAI_REQUIRED_COLUMNS = [
    "NAMA", "NIM", "KODE KELAS PAI", "PROGRAM STUDI",
    "PRESENSI", "BACAAN", "HAFALAN", "EVALUASI", "TOTAL NILAI", "ABJAD",
]

PESERTA_COLUMN_ALIASES = {
    "nama": ["Nama", "NAMA", "nama", "Nama Lengkap", "NAMA LENGKAP"],
    "jenis_kelamin": [
        "Jenis Kelamin", "JENIS KELAMIN", "jenis kelamin", "Gender", "GENDER",
        "L/P", "JK",
    ],
    "nim": ["NIM", "Nim", "nim", "NPM", "npm", "No Induk", "Nomor Induk"],
    "prodi": ["Prodi", "PRODI", "prodi", "Program Studi", "PROGRAM STUDI", "program studi"],
    "kode_kelas_pai": [
        "Kode Kelas PAI", "KODE KELAS PAI", "kode kelas pai", "Kelas PAI", "KELAS PAI",
        "kelas pai", "Kode PAI", "KODE PAI", "kode pai",
    ],
}

NILAI_COLUMN_ALIASES = {
    "nama_nilai": ["NAMA", "Nama", "nama", "Nama Lengkap", "NAMA LENGKAP"],
    "nim": ["NIM", "Nim", "nim", "NPM", "npm", "No Induk", "Nomor Induk"],
    "kode_kelas_pai_nilai": [
        "KODE KELAS PAI", "Kode Kelas PAI", "kode kelas pai",
        "KELAS PAI", "Kelas PAI", "kelas pai",
        "KODE PAI", "Kode PAI", "kode pai",
    ],
    "prodi_nilai": [
        "PROGRAM STUDI", "Program Studi", "program studi",
        "PRODI", "Prodi", "prodi",
    ],
    "presensi": ["PRESENSI", "Presensi", "presensi", "Presensi Kehadiran", "KEHADIRAN", "Kehadiran"],
    "bacaan": ["BACAAN", "Bacaan", "bacaan", "NGAJI", "Ngaji", "ngaji"],
    "hafalan": ["HAFALAN", "Hafalan", "hafalan", "PENUGASAN", "Penugasan", "penugasan"],
    "evaluasi": ["EVALUASI", "Evaluasi", "evaluasi"],
    "total_nilai": [
        "TOTAL NILAI", "Total Nilai", "total nilai", "TOTAL_NILAI", "total_nilai",
        "TOTAL", "Total", "total", "Nilai Akhir", "NILAI AKHIR",
    ],
    "abjad": ["ABJAD", "Abjad", "abjad", "Huruf", "HURUF", "huruf", "Nilai Huruf", "NILAI HURUF", "Grade", "GRADE"],
}

REKAP_COLUMN_ALIASES = {
    "nim": ["NIM", "Nim", "nim", "NPM", "npm", "No Induk", "Nomor Induk"],
    "prodi": ["Prodi", "PRODI", "prodi", "Program Studi", "PROGRAM STUDI", "program studi"],
    "kode_kelas_pai": [
        "Kode Kelas PAI", "KODE KELAS PAI", "kode kelas pai", "Kelas PAI", "KELAS PAI",
        "kelas pai", "Kode PAI", "KODE PAI", "kode pai",
    ],
}

REKAP_REQUIRED_COLUMN_LABELS = {"nim": "NIM", "prodi": "Prodi", "kode_kelas_pai": "Kode Kelas PAI"}
REKAP_INTERNAL_COLUMNS = {
    "nim": "__rekap_nim", "prodi": "__rekap_prodi", "kode_kelas_pai": "__rekap_kode_kelas_pai",
}

FINAL_COLUMNS = [
    "nama", "jenis_kelamin", "nim", "prodi", "kode_kelas_pai",
    "nama_nilai", "kode_kelas_pai_nilai", "prodi_nilai",
    "presensi", "bacaan", "hafalan", "evaluasi", "total_nilai", "abjad",
    "status_nilai", "status_validasi", "catatan_validasi",
]

FINAL_COLUMN_LABELS = {
    "nama": "Nama", "jenis_kelamin": "Jenis Kelamin", "nim": "NIM", "prodi": "Prodi",
    "kode_kelas_pai": "Kode Kelas PAI",
    "nama_nilai": "Nama dari File Nilai",
    "kode_kelas_pai_nilai": "Kode Kelas PAI dari File Nilai",
    "prodi_nilai": "Program Studi dari File Nilai",
    "presensi": "Presensi", "bacaan": "Bacaan",
    "hafalan": "Hafalan", "evaluasi": "Evaluasi", "total_nilai": "Total Nilai", "abjad": "Abjad",
    "status_nilai": "Status Nilai", "status_validasi": "Status Validasi",
    "catatan_validasi": "Catatan Validasi",
}

REKAP_EXPORT_EXCLUDED_COLUMNS = ("Status Nilai", "Status Validasi", "Catatan Validasi")

EXPORT_PER_KELAS_COLUMNS = [
    "nama", "jenis_kelamin", "nim", "prodi", "kode_kelas_pai",
    "presensi", "bacaan", "hafalan", "evaluasi", "total_nilai", "abjad",
]

EXPORT_PER_KELAS_COLUMN_LABELS = {
    "nama": "Nama", "jenis_kelamin": "Jenis Kelamin", "nim": "NIM", "prodi": "Prodi",
    "kode_kelas_pai": "Kode Kelas PAI",
    "presensi": "PRESENSI", "bacaan": "BACAAN", "hafalan": "HAFALAN",
    "evaluasi": "EVALUASI", "total_nilai": "TOTAL NILAI", "abjad": "ABJAD",
}

PROBLEM_TYPE_ORDER = [
    "NIM kosong di file master",
    "NIM duplikat di file master",
    "Data identitas kosong di file master",
    "NIM kosong di file nilai",
    "NIM duplikat di file nilai",
    "NIM berbeda antara file master dan file nilai",
    "NIM di file nilai tidak ada di file peserta",
    "Peserta belum ada di file nilai",
    "Data identitas kosong di file nilai",
    "Nama berbeda antara file peserta dan file nilai",
    "Kode Kelas PAI berbeda antara file peserta dan file nilai",
    "Program Studi berbeda antara file peserta dan file nilai",
    "Nilai belum diisi",
    "Komponen nilai kosong",
    "Abjad kosong",
    "Total Nilai kosong",
    "Nilai tidak valid atau di luar rentang",
]

SCORE_RANGE_CONFIG = {
    "presensi": {"label": "PRESENSI", "min": 0, "max": 100},
    "bacaan": {"label": "BACAAN", "min": 0, "max": 100},
    "hafalan": {"label": "HAFALAN", "min": 0, "max": 100},
    "evaluasi": {"label": "EVALUASI", "min": 0, "max": 100},
    "total_nilai": {"label": "TOTAL NILAI", "min": 0, "max": 100},
}

# --- Konfigurasi mode Rekap Pembagian Kelas Jilid ---

MASTER_REQUIRED_COLUMN_LABELS = {
    "nama": "Nama", "jenis_kelamin": "Jenis Kelamin", "nim": "NIM",
    "kode_kelas_pai": "Kelas PAI", "prodi": "Program Studi",
}

PENILAIAN_TASHIH_COLUMN_ALIASES = {
    "nama_nilai": ["NAMA", "Nama", "nama"],
    "nim": ["NIM", "Nim", "nim", "NPM", "npm"],
    "prodi_nilai": ["PRODI", "Prodi", "prodi", "Program Studi", "PROGRAM STUDI"],
    "total_nilai": [
        "Total", "TOTAL", "Total Nilai", "TOTAL NILAI", "total", "total nilai",
    ],
}

PENILAIAN_TASHIH_REQUIRED_COLUMN_LABELS = {"nim": "NIM", "total_nilai": "Total Nilai"}

JILID_TOTAL_RANGE = {"min": 0, "max": 100}

JILID_LABELS = ["Jilid 1", "Jilid 2", "Jilid 3", "Jilid 4"]

JILID_GENDER_SHEET_LABELS = [("L", "Laki-laki"), ("P", "Perempuan")]

JILID_OUTPUT_COLUMNS = ["nama", "jenis_kelamin", "nim", "kode_kelas_pai", "prodi", "keterangan"]

JILID_OUTPUT_COLUMN_LABELS = {
    "nama": "Nama", "jenis_kelamin": "Jenis Kelamin", "nim": "NIM",
    "kode_kelas_pai": "Kelas PAI", "prodi": "Program Studi", "keterangan": "Keterangan",
}

JILID_AUTO_ASSIGN_NOTE = "Otomatis Jilid 1 - tidak ikut tes tashih gelombang ini"
JILID_EMPTY_SCORE_NOTE = "Otomatis Jilid 1 - Total Nilai kosong atau bukan angka"

JILID_NAME_SIMILARITY_THRESHOLD = 0.88

# Kalimat "Keterangan" di tabel Data Bermasalah Rekap Jilid. Ditulis agar
# panitia (non-teknis) langsung paham apa masalahnya, kenapa itu masalah,
# dan apa yang perlu dilakukan.
# Masalah yang ditampilkan hanya ketidaksesuaian antara file nilai dan file master:
# 1. NIM di file nilai tidak ditemukan di file master
# 2. Nama berbeda jauh antara file master dan file nilai (NIM sama)
# 3. Jenis Kelamin di file master tidak dikenali (L/P)
JILID_PROBLEM_DUPLICATE_NIM = (
    "NIM ini muncul lebih dari sekali di file penilaian. Baris duplikat ini disisihkan ke Data Bermasalah "
    "(sistem memakai data baris terakhir untuk kelas Jilid)."
)
JILID_PROBLEM_NIM_NOT_IN_MASTER = (
    "NIM ini ada nilainya di file penilaian, tapi tidak ditemukan di file master. "
    "Kemungkinan NIM salah ketik, atau mahasiswa ini memang belum terdaftar di file master."
)
JILID_PROBLEM_GENDER_UNKNOWN = (
    "Kolom Jenis Kelamin mahasiswa ini kosong/tidak dikenali (bukan L atau P) di file master, "
    "jadi sistem tidak bisa menentukan masuk sheet Laki-laki atau Perempuan. "
    "Mohon lengkapi Jenis Kelamin di file master lalu proses ulang."
)
JILID_PROBLEM_NAME_MISMATCH = (
    "Nama di file master dan file penilaian berbeda jauh untuk NIM yang sama. "
    "Kemungkinan NIM salah ketik atau tertukar dengan mahasiswa lain. "
    "Mohon dicek manual sebelum dimasukkan ke kelas Jilid."
)
JILID_PROBLEM_SCORE_OUT_OF_RANGE = (
    "Total Nilai ({total_score:g}) di luar rentang wajar {minimum:g}-{maximum:g}, "
    "kemungkinan salah input. Mohon dicek ulang angkanya di file penilaian."
)

# Label kategori singkat (kolom "Jenis Masalah") untuk breakdown jumlah
# masalah per jenis di Rekap Jilid.
JILID_PROBLEM_TYPE_DUPLICATE_NIM = "NIM Duplikat di File Penilaian"
JILID_PROBLEM_TYPE_NIM_NOT_IN_MASTER = "NIM Tidak Ditemukan di File Master"
JILID_PROBLEM_TYPE_GENDER_UNKNOWN = "Jenis Kelamin Tidak Dikenali"
JILID_PROBLEM_TYPE_NAME_MISMATCH = "Nama Berbeda (Master vs Penilaian)"
JILID_PROBLEM_TYPE_SCORE_OUT_OF_RANGE = "Total Nilai di Luar Rentang"

JILID_PROBLEM_TYPE_ORDER = [
    JILID_PROBLEM_TYPE_DUPLICATE_NIM,
    JILID_PROBLEM_TYPE_NIM_NOT_IN_MASTER,
    JILID_PROBLEM_TYPE_GENDER_UNKNOWN,
    JILID_PROBLEM_TYPE_NAME_MISMATCH,
    JILID_PROBLEM_TYPE_SCORE_OUT_OF_RANGE,
]


def jilid_sheet_name(jilid_label: str, gender_label: str) -> str:
    """Nama sheet Excel untuk kombinasi Jilid + Jenis Kelamin pada hasil Rekap Jilid.

    Dipakai bersama oleh export (``jilid_service``) dan pembacaan ulang file hasil
    Rekap Jilid (``tentor_service``) agar penamaan sheet selalu konsisten.
    """
    return f"{jilid_label} - {gender_label}"[:31]


# --- Konfigurasi mode Pembagian Tentor ---

TENTOR_OUTPUT_COLUMNS = list(JILID_OUTPUT_COLUMN_LABELS.values())
