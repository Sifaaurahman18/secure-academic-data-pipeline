from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
COMPONENTS = DATA / "komponen_pipeline_p03.csv"
FLOWS = DATA / "aliran_pipeline_p03.csv"
SCENARIO = DATA / "skenario_pipeline_p03.md"
DICTIONARY = DATA / "kamus_data_p03.md"
MANIFEST = DATA / "manifest.sha256"

EXPECTED_COMPONENT_COLUMNS = [
    "candidate_id",
    "nama_kandidat",
    "petunjuk_peran",
    "data_utama",
    "aktor_atau_identitas",
    "status_p03",
]
EXPECTED_FLOW_COLUMNS = [
    "event_id",
    "urutan_konteks",
    "narasi_perpindahan",
    "nama_data",
    "pemicu",
    "kondisi_atau_asumsi",
]
EXPECTED_CANDIDATE_IDS = [f"C-{index:02d}" for index in range(1, 16)]
EXPECTED_EVENT_IDS = [f"EV-{index:02d}" for index in range(1, 21)]
EXPECTED_MANIFEST = {
    "data/komponen_pipeline_p03.csv",
    "data/aliran_pipeline_p03.csv",
    "data/skenario_pipeline_p03.md",
    "data/kamus_data_p03.md",
}
REQUIRED_SCENARIOS = [
    "file CSV dimodifikasi sebelum diproses",
    "input tidak valid merusak pipeline",
    "akun aplikasi menggunakan privilege berlebihan",
    "SQL injection pada akses data",
    "pengguna mengakses record di luar haknya",
    "secret ditulis di kode atau log",
    "output atau log memuat data sensitif berlebihan",
    "backup tidak dapat dipulihkan",
    "manifest/checksum tidak diperiksa",
    "starter API mengembalikan error yang membocorkan detail internal",
]


def fail(message: str) -> None:
    raise SystemExit(f"GAGAL: {message}")


def load_csv(path: Path, expected_columns: list[str]) -> list[dict[str, str]]:
    if not path.exists():
        fail(f"berkas tidak ditemukan: {path.relative_to(ROOT)}")
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames or [])
        if columns != expected_columns:
            fail(f"kolom {path.name} tidak sesuai: {columns}")
        rows = list(reader)
    if not rows:
        fail(f"{path.name} tidak memiliki baris data")
    for row_number, row in enumerate(rows, start=2):
        empty = [key for key, value in row.items() if value is None or not value.strip()]
        if empty:
            fail(f"nilai kosong pada {path.name} baris {row_number}: {', '.join(empty)}")
    return rows


def parse_manifest() -> dict[str, str]:
    if not MANIFEST.exists():
        fail("manifest.sha256 tidak ditemukan")
    entries: dict[str, str] = {}
    for line_number, raw in enumerate(MANIFEST.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip():
            continue
        parts = raw.split(maxsplit=1)
        if len(parts) != 2 or not re.fullmatch(r"[0-9a-f]{64}", parts[0]):
            fail(f"format manifest tidak sah pada baris {line_number}")
        relative = parts[1].lstrip("* ").replace("\\", "/")
        if relative in entries:
            fail(f"entri manifest ganda: {relative}")
        entries[relative] = parts[0]
    return entries


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    components = load_csv(COMPONENTS, EXPECTED_COMPONENT_COLUMNS)
    flows = load_csv(FLOWS, EXPECTED_FLOW_COLUMNS)

    candidate_ids = [row["candidate_id"] for row in components]
    event_ids = [row["event_id"] for row in flows]
    if candidate_ids != EXPECTED_CANDIDATE_IDS:
        fail(f"Candidate ID harus C-01..C-15: {candidate_ids}")
    if event_ids != EXPECTED_EVENT_IDS:
        fail(f"Event ID harus EV-01..EV-20: {event_ids}")
    if len(set(candidate_ids)) != len(candidate_ids):
        fail("Candidate ID tidak unik")
    if len(set(event_ids)) != len(event_ids):
        fail("Event ID tidak unik")
    if [int(row["urutan_konteks"]) for row in flows] != list(range(1, 21)):
        fail("urutan_konteks harus 1..20")
    if any(row["status_p03"] != "model_perencanaan" for row in components):
        fail("status_p03 harus model_perencanaan")

    forbidden_answer_columns = {
        "jenis_komponen",
        "component_id",
        "flow_id",
        "asal_id",
        "tujuan_id",
        "trust_boundary",
        "stride",
        "risk_id",
        "mitigasi",
    }
    if forbidden_answer_columns.intersection(EXPECTED_COMPONENT_COLUMNS + EXPECTED_FLOW_COLUMNS):
        fail("CSV membocorkan kolom jawaban DFD/threat model")

    scenario_text = SCENARIO.read_text(encoding="utf-8")
    for phrase in REQUIRED_SCENARIOS:
        if phrase not in scenario_text:
            fail(f"skenario minimum hilang: {phrase}")
    if scenario_text.count("[BELUM DITETAPKAN]") < 2:
        fail("penanda informasi yang belum tersedia tidak cukup")

    dictionary_text = DICTIONARY.read_text(encoding="utf-8")
    required_dictionary_terms = [
        "`candidate_id`",
        "`event_id`",
        "bukan jawaban DFD final",
        "`asal_id` dan `tujuan_id`",
        "trust boundary",
        "kategori STRIDE",
        "Risk ID",
    ]
    for term in required_dictionary_terms:
        if term not in dictionary_text:
            fail(f"kamus belum menjelaskan: {term}")

    entries = parse_manifest()
    if set(entries) != EXPECTED_MANIFEST:
        fail(f"isi manifest harus tepat empat aset: {sorted(entries)}")
    for relative, expected_digest in entries.items():
        path = ROOT / relative
        if not path.exists():
            fail(f"aset manifest tidak ditemukan: {relative}")
        if digest(path) != expected_digest:
            fail(f"hash tidak sesuai: {relative}")

    print("PEMERIKSAAN ASET P03")
    print(f"Kandidat komponen    : {len(components)}")
    print(f"Peristiwa aliran     : {len(flows)}")
    print("Urutan ID input      : valid")
    print("Nilai kosong         : tidak ditemukan")
    print(f"Skenario minimum     : {len(REQUIRED_SCENARIOS)}")
    print("Jawaban DFD final    : sengaja belum ditetapkan")
    print("Kamus data           : tersedia dan selaras")
    print("Manifest SHA-256     : sesuai")
    print("ASET P03 SIAP DIGUNAKAN")


if __name__ == "__main__":
    main()
