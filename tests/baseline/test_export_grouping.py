"""Periksa pilihan sheet rekap final dan urutan peserta di dalamnya."""

from io import BytesIO
from pathlib import Path
import sys
import unittest
import zipfile

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from backend.app.services.excel_service import export_excel, export_excel_per_prodi, export_per_kelas_zip, export_per_prodi_zip
from backend.app.services.processing import process_rekap
from backend.app.services.rapikan_service import export_rekap_by_kelas_prodi, normalize_rekap_columns


class ExportGroupingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.results = {"rekap": pd.DataFrame([
            {"nim": "240003", "nama": "C", "kode_kelas_pai": "1A", "prodi": "Biologi"},
            {"nim": "240002", "nama": "B", "kode_kelas_pai": "2B", "prodi": "Biologi"},
            {"nim": "240001", "nama": "A", "kode_kelas_pai": "1A", "prodi": "Fisika"},
            {"nim": "240004", "nama": "D", "kode_kelas_pai": "2B", "prodi": "Fisika"},
        ])}

    def test_per_prodi_joins_classes_and_sorts_nim(self) -> None:
        with pd.ExcelFile(BytesIO(export_excel_per_prodi(self.results))) as book:
            self.assertEqual(book.sheet_names, ["Biologi", "Fisika"])
            biologi = pd.read_excel(book, sheet_name="Biologi", dtype=str)
            self.assertEqual(biologi["NIM"].tolist(), ["240002", "240003"])
            self.assertEqual(biologi["Kode Kelas PAI"].tolist(), ["2B", "1A"])

    def test_per_kelas_sorts_nim(self) -> None:
        with pd.ExcelFile(BytesIO(export_excel(self.results))) as book:
            self.assertEqual(book.sheet_names, ["1A", "2B"])
            kelas = pd.read_excel(book, sheet_name="1A", dtype=str)
            self.assertEqual(kelas["NIM"].tolist(), ["240001", "240003"])

    def test_zip_per_kelas_groups_workbooks_and_students_by_prodi(self) -> None:
        results = {"rekap": pd.DataFrame([
            {"kode_kelas_pai": "AI001", "prodi": "S1 Teknik Mesin"},
            {"kode_kelas_pai": "AI002", "prodi": "Fisika"},
            {"kode_kelas_pai": "AI002", "prodi": "Biologi"},
            {"kode_kelas_pai": "AI002", "prodi": "Fisika"},
            {"kode_kelas_pai": "AI003", "prodi": None},
        ])}
        with zipfile.ZipFile(BytesIO(export_per_kelas_zip(results))) as archive:
            expected = {
                "S1 Teknik Mesin/AI001 - S1 Teknik Mesin.xlsx": ["S1 Teknik Mesin"],
                "Biologi/AI002 - Biologi.xlsx": ["Biologi"],
                "Fisika/AI002 - Fisika.xlsx": ["Fisika", "Fisika"],
                "Tanpa Prodi/AI003 - Tanpa Prodi.xlsx": [""],
            }
            self.assertCountEqual(archive.namelist(), expected)
            for path, programs in expected.items():
                sheet = pd.read_excel(BytesIO(archive.read(path)), keep_default_na=False)
                self.assertEqual(sheet["Prodi"].tolist(), programs)

    def test_zip_sorts_students_by_nim_in_each_file(self) -> None:
        results = {"rekap": pd.DataFrame([
            {"nim": "003", "nama": "Adi", "kode_kelas_pai": "1A", "prodi": "Fisika"},
            {"nim": "004", "nama": "Budi", "kode_kelas_pai": "2B", "prodi": "Biologi"},
            {"nim": "001", "nama": "Yuni", "kode_kelas_pai": "1A", "prodi": "Fisika"},
            {"nim": "002", "nama": "Zaki", "kode_kelas_pai": "2B", "prodi": "Biologi"},
        ])}
        expected = {"Fisika": ["001", "003"], "Biologi": ["002", "004"]}
        for export in (export_per_kelas_zip, export_per_prodi_zip):
            with self.subTest(export=export.__name__), zipfile.ZipFile(BytesIO(export(results))) as archive:
                for path in archive.namelist():
                    sheet = pd.read_excel(BytesIO(archive.read(path)), dtype=str)
                    self.assertEqual(sheet["NIM"].tolist(), expected[sheet["Prodi"].iloc[0]])

    def test_zip_per_kelas_handles_filename_collisions(self) -> None:
        results = {"rekap": pd.DataFrame([
            {"kode_kelas_pai": "A/B", "prodi": "D4 A/B"},
            {"kode_kelas_pai": "A_B", "prodi": "D4 A/B"},
            {"kode_kelas_pai": "A_B", "prodi": "D4 A_B"},
        ])}
        with zipfile.ZipFile(BytesIO(export_per_kelas_zip(results))) as archive:
            self.assertCountEqual(archive.namelist(), [
                "D4 A_B/A_B - D4 A_B.xlsx", "D4 A_B/A_B - D4 A_B (2).xlsx",
                "D4 A_B (2)/A_B - D4 A_B.xlsx",
            ])

    def test_zip_per_prodi_contains_one_sorted_excel_per_prodi(self) -> None:
        with zipfile.ZipFile(BytesIO(export_per_prodi_zip(self.results))) as archive:
            self.assertEqual(archive.namelist(), ["Rekap_Prodi_Biologi.xlsx", "Rekap_Prodi_Fisika.xlsx"])
            with pd.ExcelFile(BytesIO(archive.read("Rekap_Prodi_Biologi.xlsx"))) as book:
                biologi = pd.read_excel(book, dtype=str)
                self.assertEqual(book.sheet_names, ["Biologi"])
                self.assertEqual(biologi["NIM"].tolist(), ["240002", "240003"])
                self.assertEqual(biologi["Kode Kelas PAI"].tolist(), ["2B", "1A"])

    def test_rekap_spreadsheets_exclude_status_columns(self) -> None:
        results = {"rekap": pd.DataFrame([{
            "nim": "240001", "nama": "A", "kode_kelas_pai": "1A", "prodi": "Fisika",
            "jenis_kelamin": "P", "nama_nilai": "B", "kode_kelas_pai_nilai": "2B",
            "prodi_nilai": "Biologi", "presensi": 100, "bacaan": 85, "hafalan": 80,
            "evaluasi": 95, "total_nilai": 90, "abjad": "A",
            "status_nilai": "Sudah Ada Nilai", "status_validasi": "Valid",
            "catatan_validasi": "-",
        }])}
        excluded = {"Status Nilai", "Status Validasi", "Catatan Validasi"}
        for export in (export_per_kelas_zip, export_per_prodi_zip):
            with self.subTest(export=export.__name__):
                with zipfile.ZipFile(BytesIO(export(results))) as archive:
                    with pd.ExcelFile(BytesIO(archive.read(archive.namelist()[0]))) as book:
                        sheet = pd.read_excel(book, dtype=str)
                        self.assertEqual(sheet.columns.tolist(), [
                            "Nama", "Jenis Kelamin", "NIM", "Prodi", "Kode Kelas PAI",
                            "Presensi", "Bacaan", "Hafalan", "Evaluasi", "Total Nilai", "Abjad",
                        ])
                        self.assertEqual(sheet.iloc[0].tolist(), [
                            "A", "P", "240001", "Fisika", "1A", "100", "85", "80", "95", "90", "A",
                        ])

        source = pd.DataFrame([{
            "Nama": "A", "NIM": "240001", "Kode Kelas PAI": "1A", "Prodi": "Fisika",
            "Status Nilai": "Sudah Ada Nilai", "Status Validasi": "Valid",
            "Catatan Validasi": "-",
        }])
        normalized, missing = normalize_rekap_columns(source)
        self.assertFalse(missing)
        with pd.ExcelFile(BytesIO(export_rekap_by_kelas_prodi(normalized))) as book:
            sheet = pd.read_excel(book, dtype=str)
            self.assertTrue(excluded.isdisjoint(sheet.columns))
            self.assertEqual(sheet["NIM"].tolist(), ["240001"])

    def test_zip_per_prodi_merges_prodi_variants(self) -> None:
        results = {"rekap": pd.DataFrame([
            {"nim": "2", "prodi": "S1 Ilmu Komunikasi1"},
            {"nim": "1", "prodi": "S1 ILMU KOMUNIKASI"},
        ])}
        with zipfile.ZipFile(BytesIO(export_per_prodi_zip(results))) as archive:
            self.assertEqual(archive.namelist(), ["Rekap_Prodi_S1_Ilmu_Komunikasi.xlsx"])
            with pd.ExcelFile(BytesIO(archive.read(archive.namelist()[0]))) as book:
                self.assertEqual(pd.read_excel(book, dtype=str)["NIM"].tolist(), ["1", "2"])

    def test_per_prodi_merges_typo_but_keeps_degree_separate(self) -> None:
        results = {"rekap": pd.DataFrame([
            {"nim": "240004", "nama": "D", "kode_kelas_pai": "1A", "prodi": "D4 Analisis Peforma Olahraga"},
            {"nim": "240001", "nama": "A", "kode_kelas_pai": "2B", "prodi": "D4 Analisis Performa Olahraga"},
            {"nim": "240003", "nama": "C", "kode_kelas_pai": "1A", "prodi": "S1 ILMU KOMUNIKASI"},
            {"nim": "240002", "nama": "B", "kode_kelas_pai": "2B", "prodi": "S1 Ilmu Komunikasi1"},
            {"nim": "240005", "nama": "E", "kode_kelas_pai": "2B", "prodi": "D4 Ilmu Komunikasi"},
        ])}
        with pd.ExcelFile(BytesIO(export_excel_per_prodi(results))) as book:
            self.assertEqual(book.sheet_names, [
                "D4 Analisis Performa Olahraga", "D4 Ilmu Komunikasi", "S1 Ilmu Komunikasi",
            ])
            olahraga = pd.read_excel(book, sheet_name="D4 Analisis Performa Olahraga", dtype=str)
            komunikasi = pd.read_excel(book, sheet_name="S1 Ilmu Komunikasi", dtype=str)
            self.assertEqual(olahraga["NIM"].tolist(), ["240001", "240004"])
            self.assertEqual(olahraga["Prodi"].unique().tolist(), ["D4 Analisis Performa Olahraga"])
            self.assertEqual(komunikasi["NIM"].tolist(), ["240002", "240003"])

    def test_process_rekap_uses_canonical_prodi_for_validation(self) -> None:
        peserta = pd.DataFrame([{
            "nim": "240001", "nama": "A", "jenis_kelamin": "P",
            "kode_kelas_pai": "1A", "prodi": "S1 Ilmu Komunikasi1",
        }, {
            "nim": "240002", "nama": "B", "jenis_kelamin": "L",
            "kode_kelas_pai": "1A", "prodi": "S1 ILMU KOMUNIKASI",
        }])
        nilai = pd.DataFrame([{
            "nim": "240001", "nama_nilai": "A", "kode_kelas_pai_nilai": "1A",
            "prodi_nilai": "S1 ILMU KOMUNIKASI", "presensi": "90", "bacaan": "90",
            "hafalan": "90", "evaluasi": "90", "total_nilai": "90", "abjad": "A",
        }])
        rekap = process_rekap(peserta, nilai)["rekap"]
        self.assertEqual(rekap["prodi"].unique().tolist(), ["S1 Ilmu Komunikasi"])
        self.assertFalse(rekap["prodi_berbeda"].any())


if __name__ == "__main__":
    unittest.main()
