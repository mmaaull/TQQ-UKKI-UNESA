"""Export Excel TQQ tanpa ketergantungan Streamlit."""

import re
import zipfile
from io import BytesIO
from typing import Dict, Literal

import pandas as pd

from backend.app.core.config import (
    EXPORT_PER_KELAS_COLUMN_LABELS,
    EXPORT_PER_KELAS_COLUMNS,
    FINAL_COLUMN_LABELS,
    FINAL_COLUMNS,
    NILAI_REQUIRED_COLUMNS,
    PESERTA_REQUIRED_COLUMNS,
    SCORE_RANGE_CONFIG,
)
from backend.app.utils.helpers import is_blank, safe_filename_part, safe_sheet_name
from backend.app.utils.prodi import canonical_prodi_map


def create_template_excel() -> bytes:
    peserta_df = pd.DataFrame(columns=PESERTA_REQUIRED_COLUMNS)
    nilai_df = pd.DataFrame(columns=NILAI_REQUIRED_COLUMNS)
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        peserta_df.to_excel(writer, sheet_name="Template Peserta", index=False)
        nilai_df.to_excel(writer, sheet_name="Template Nilai", index=False)
    return output.getvalue()


def reorder_and_rename(df: pd.DataFrame) -> pd.DataFrame:
    available_cols = [col for col in FINAL_COLUMNS if col in df.columns]
    result = df[available_cols].copy()
    return result.rename(columns=FINAL_COLUMN_LABELS)


def reorder_rekap_export(df: pd.DataFrame) -> pd.DataFrame:
    """Urutkan peserta berdasarkan NIM dan susun kolom setiap file Excel di dalam ZIP."""
    if "nim" in df.columns:
        df = df.sort_values(by="nim", kind="stable")
    columns = [col for col in EXPORT_PER_KELAS_COLUMNS if col in df.columns]
    return df[columns].rename(columns=FINAL_COLUMN_LABELS)


def reorder_export_per_kelas(df: pd.DataFrame) -> pd.DataFrame:
    """Menyusun kolom final khusus export per Kode Kelas PAI."""
    result = pd.DataFrame()
    for col in EXPORT_PER_KELAS_COLUMNS:
        label = EXPORT_PER_KELAS_COLUMN_LABELS[col]
        if col in df.columns:
            result[label] = df[col]
        else:
            result[label] = ""
    return result


def _export_excel_grouped(results: Dict[str, pd.DataFrame], group_by: Literal["kode_kelas_pai", "prodi"]) -> bytes:
    """Export satu sheet per kelompok dengan isi setiap sheet terurut NIM."""
    output = BytesIO()
    rekap = results["rekap"].copy()
    if group_by == "prodi" and not rekap.empty:
        prodi_map = canonical_prodi_map(rekap["prodi"])
        rekap["prodi"] = rekap["prodi"].apply(
            lambda value: prodi_map.get(str(value).strip(), value)
        )
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        if rekap.empty:
            pd.DataFrame(columns=list(EXPORT_PER_KELAS_COLUMN_LABELS.values())).to_excel(writer, sheet_name="Data Kosong", index=False)
        else:
            used_sheet_names = set()
            for value, group in rekap.groupby(group_by, dropna=False, sort=group_by == "prodi"):
                fallback = "Tanpa Kelas" if group_by == "kode_kelas_pai" else "Tanpa Prodi"
                group_label = fallback if is_blank(value) else str(value).strip()
                base_sheet_name = safe_sheet_name(group_label)
                sheet_name = base_sheet_name
                counter = 2
                while sheet_name in used_sheet_names:
                    suffix = f"_{counter}"
                    sheet_name = safe_sheet_name(base_sheet_name[: 31 - len(suffix)] + suffix)
                    counter += 1
                used_sheet_names.add(sheet_name)
                sorted_group = group.sort_values(by="nim", kind="stable")
                reorder_export_per_kelas(sorted_group).to_excel(writer, sheet_name=sheet_name, index=False)
    return output.getvalue()


def export_excel(results: Dict[str, pd.DataFrame], include_per_kelas: bool = True) -> bytes:
    """Export utama: satu file Excel berisi sheet per Kode Kelas PAI."""
    return _export_excel_grouped(results, "kode_kelas_pai")


def export_excel_per_prodi(results: Dict[str, pd.DataFrame]) -> bytes:
    """Export alternatif: satu file Excel berisi sheet per Prodi."""
    return _export_excel_grouped(results, "prodi")


def export_data_bermasalah_excel(results: Dict[str, pd.DataFrame]) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        results["masalah_ringkasan"].to_excel(writer, sheet_name="Ringkasan Masalah", index=False)
        results["data_bermasalah"].to_excel(writer, sheet_name="Data Bermasalah", index=False)
        reorder_and_rename(results["perlu_dicek"]).to_excel(writer, sheet_name="Peserta Perlu Dicek", index=False)
    return output.getvalue()


def build_export_sheet_preview(results: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    rekap = results["rekap"].copy()
    if rekap.empty:
        return pd.DataFrame(columns=["Kode Kelas PAI", "Nama Sheet", "Jumlah Peserta", "Sudah Ada Nilai", "Belum Ada Nilai", "Perlu Dicek", "Status Export"])

    rows = []
    used_sheet_names = set()
    for kelas, group in rekap.groupby("kode_kelas_pai", dropna=False, sort=False):
        kelas_label = "Tanpa Kelas" if is_blank(kelas) else str(kelas).strip()
        base_sheet_name = safe_sheet_name(kelas_label)
        sheet_name = base_sheet_name
        counter = 2
        while sheet_name in used_sheet_names:
            suffix = f"_{counter}"
            sheet_name = safe_sheet_name(base_sheet_name[: 31 - len(suffix)] + suffix)
            counter += 1
        used_sheet_names.add(sheet_name)
        perlu_dicek = int((group["status_validasi"] == "Perlu Dicek").sum())
        belum_ada = int((group["status_nilai"] == "Belum Ada Nilai").sum())
        rows.append({
            "Kode Kelas PAI": kelas_label, "Nama Sheet": sheet_name, "Jumlah Peserta": int(len(group)),
            "Sudah Ada Nilai": int((group["status_nilai"] == "Sudah Ada Nilai").sum()),
            "Belum Ada Nilai": belum_ada, "Perlu Dicek": perlu_dicek,
            "Status Export": "Perlu dicek" if perlu_dicek or belum_ada else "Aman",
        })
    return pd.DataFrame(rows)


def export_laporan_validasi_excel(results: Dict[str, pd.DataFrame]) -> bytes:
    output = BytesIO()
    data_bermasalah = results["data_bermasalah"].copy()
    preview_sheet = build_export_sheet_preview(results)
    rentang_df = pd.DataFrame([{"Kolom": config["label"], "Nilai Minimum": config["min"], "Nilai Maksimum": config["max"], "Keterangan": "Nilai kosong dicek sebagai masalah terpisah; validasi rentang hanya untuk nilai yang terisi."} for config in SCORE_RANGE_CONFIG.values()])
    laporan_ringkas = pd.DataFrame([
        {"Indikator": "Total Peserta", "Jumlah": len(results["rekap"])},
        {"Indikator": "Sudah Ada Nilai", "Jumlah": len(results["sudah_ada_nilai"])},
        {"Indikator": "Belum Ada Nilai", "Jumlah": len(results["belum_ada_nilai"])},
        {"Indikator": "Peserta Perlu Dicek", "Jumlah": len(results["perlu_dicek"])},
        {"Indikator": "Total Baris Masalah", "Jumlah": len(data_bermasalah)},
        {"Indikator": "Jumlah Sheet Export", "Jumlah": len(preview_sheet)},
    ])
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        laporan_ringkas.to_excel(writer, sheet_name="Ringkasan Validasi", index=False)
        results["masalah_ringkasan"].to_excel(writer, sheet_name="Ringkasan Masalah", index=False)
        preview_sheet.to_excel(writer, sheet_name="Preview Sheet Export", index=False)
        rentang_df.to_excel(writer, sheet_name="Aturan Rentang Nilai", index=False)
        data_bermasalah.to_excel(writer, sheet_name="Semua Masalah", index=False)
        reorder_and_rename(results["perlu_dicek"]).to_excel(writer, sheet_name="Peserta Perlu Dicek", index=False)
        if not data_bermasalah.empty:
            used_sheet_names = {"Ringkasan Validasi", "Ringkasan Masalah", "Preview Sheet Export", "Aturan Rentang Nilai", "Semua Masalah", "Peserta Perlu Dicek"}
            for jenis, group in data_bermasalah.groupby("Jenis Masalah", sort=False):
                sheet_name = safe_sheet_name(str(jenis)[:31])
                base_sheet_name = sheet_name
                counter = 2
                while sheet_name in used_sheet_names:
                    suffix = f"_{counter}"
                    sheet_name = safe_sheet_name(base_sheet_name[: 31 - len(suffix)] + suffix)
                    counter += 1
                used_sheet_names.add(sheet_name)
                group.to_excel(writer, sheet_name=sheet_name, index=False)
    return output.getvalue()


def _zip_name_part(label: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", label)
    return cleaned.encode("utf-8")[:240].decode("utf-8", errors="ignore").rstrip(" .") or "_"


def _unique_zip_name(stem: str, used_names: set[str], extension: str = "") -> str:
    if re.match(r"^(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³]) *(?:\.|$)", stem, re.IGNORECASE):
        stem = "_" + stem
    name = stem + extension
    counter = 2
    while name.casefold() in used_names:
        name = f"{stem} ({counter}){extension}"
        counter += 1
    used_names.add(name.casefold())
    return name


def _kelas_zip_filename(kelas_label: str, prodi_label: str, used_names: set[str]) -> str:
    # Dari batas 240 byte, sisakan pemisah dan minimal satu karakter UTF-8 untuk prodi.
    label_budget = 240 - len(" - ")
    kelas_bytes = _zip_name_part(kelas_label).encode("utf-8")[:label_budget - 4]
    prodi_bytes = _zip_name_part(prodi_label).encode("utf-8")[:label_budget - len(kelas_bytes)]
    kelas_part = kelas_bytes.decode("utf-8", errors="ignore")
    prodi_part = prodi_bytes.decode("utf-8", errors="ignore").rstrip()
    stem = f"{kelas_part} - {prodi_part}".rstrip(" .")
    return _unique_zip_name(stem, used_names, ".xlsx")


def export_per_kelas_zip(results: Dict[str, pd.DataFrame]) -> bytes:
    zip_buffer = BytesIO()
    rekap = results["rekap"]
    prodi_labels = rekap.get("prodi", pd.Series("", index=rekap.index)).map(
        lambda value: "Tanpa Prodi" if is_blank(value) else str(value).strip()
    )
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        used_folders = set()
        for prodi, peserta in rekap.groupby(prodi_labels):
            folder = _unique_zip_name(_zip_name_part(prodi), used_folders)
            used_names = set()
            for kelas, group in peserta.groupby("kode_kelas_pai", dropna=False):
                kelas_label = "Tanpa Kelas" if is_blank(kelas) else str(kelas).strip()
                excel_buffer = BytesIO()
                with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                    reorder_rekap_export(group).to_excel(writer, sheet_name=safe_sheet_name(kelas_label), index=False)
                filename = _kelas_zip_filename(kelas_label, prodi, used_names)
                zip_file.writestr(f"{folder}/{filename}", excel_buffer.getvalue())
    return zip_buffer.getvalue()


def export_per_prodi_zip(results: Dict[str, pd.DataFrame]) -> bytes:
    """Export satu file Excel per Prodi dalam arsip ZIP."""
    zip_buffer = BytesIO()
    rekap = results["rekap"].copy()
    if not rekap.empty:
        prodi_map = canonical_prodi_map(rekap["prodi"])
        rekap["prodi"] = rekap["prodi"].apply(
            lambda value: prodi_map.get(str(value).strip(), value)
        )
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        used_filenames = set()
        for prodi, group in rekap.groupby("prodi", dropna=False, sort=True):
            prodi_label = "Tanpa Prodi" if is_blank(prodi) else str(prodi).strip()
            excel_buffer = BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                reorder_rekap_export(group).to_excel(
                    writer, sheet_name=safe_sheet_name(prodi_label), index=False
                )
            base_filename = f"Rekap_Prodi_{safe_filename_part(prodi_label)}"
            filename = f"{base_filename}.xlsx"
            counter = 2
            while filename in used_filenames:
                filename = f"{base_filename}_{counter}.xlsx"
                counter += 1
            used_filenames.add(filename)
            zip_file.writestr(filename, excel_buffer.getvalue())
    return zip_buffer.getvalue()
