"use strict";

const contoh = {
  biasa: { nilai: "MHS-SYN-0007", catatan: "Pencarian biasa: kedua versi seharusnya mengembalikan nilai mahasiswa yang sama." },
  or: { nilai: "' OR '1'='1", catatan: "Syarat selalu benar membuka baris mahasiswa lain pada versi rentan. LIMIT 5 masih membatasi hasilnya." },
  union: { nilai: "' UNION SELECT program_studi, 'BOCOR', semester, kode_mk, jumlah_lulus FROM v_ringkasan_kelulusan -- ", catatan: "UNION membaca view ringkasan. Baris bertanda BOCOR berisi laporan kelulusan; tanda komentar meniadakan LIMIT 5 di belakang masukan." },
  petik: { nilai: "MHS-SYN-0007'", catatan: "Satu petik tambahan merusak susunan query rentan. Pada versi aman, petik tetap menjadi bagian nilai pencarian." },
};
const form = document.querySelector("#pencarian");
const input = document.querySelector("#masukan");
const proses = document.querySelector("#pesan-proses");
const hasil = document.querySelector("#hasil");
const tombol = document.querySelector("#bandingkan");
const status = document.querySelector("#status");
const koneksiError = document.querySelector("#masalah-koneksi");
const requestError = document.querySelector("#galat-permintaan");
const periksa = document.querySelector("#periksa");
let siap = false;
let sibuk = false;

const panels = {};
for (const [versi, judul, label, source] of [
  ["rentan", "Masukan disisipkan ke SQL", "Versi rentan", 'query = (\n    "SELECT ... FROM v_nilai_mahasiswa "\n    f"WHERE kode_mahasiswa = \'{masukan}\' LIMIT 5"\n)\nkursor.execute(query)'],
  ["aman", "Nilai dikirim sebagai parameter", "Versi aman", 'query = (\n    "SELECT ... FROM v_nilai_mahasiswa "\n    "WHERE kode_mahasiswa = %s LIMIT 5"\n)\nkursor.execute(query, (masukan,))'],
]) {
  const panel = document.querySelector("#template-hasil").content.firstElementChild.cloneNode(true);
  panel.classList.add(versi);
  panel.dataset.versi = versi;
  panel.querySelector("h2").textContent = judul;
  panel.querySelector(".version-label").textContent = label;
  panel.querySelector(".python").textContent = source;
  hasil.append(panel);
  panels[versi] = panel;
}

function pesan(element, text) {
  element.textContent = text;
  element.hidden = !text;
}

async function ambil(url, options = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 16000);
  try {
    const response = await fetch(url, { ...options, signal: controller.signal });
    if (!response.ok) {
      let detail = `Permintaan gagal (${response.status}).`;
      try { const body = await response.json(); if (typeof body.detail === "string") detail = body.detail; } catch (_) { /* Gunakan status HTTP. */ }
      throw new Error(detail);
    }
    return await response.json();
  } finally {
    clearTimeout(timer);
  }
}

function aturSibuk(value) {
  sibuk = value;
  input.disabled = value;
  document.querySelector("#skenario").disabled = value;
  periksa.disabled = value;
  tombol.disabled = value || !siap;
  tombol.textContent = value ? "Membandingkan..." : "Bandingkan hasil";
  hasil.setAttribute("aria-busy", String(value));
}

function tampilkan(versi, data, batas) {
  const panel = panels[versi];
  panel.querySelector(".sql").textContent = data.query;
  panel.querySelector(".params").textContent = versi === "rentan" ? "Tidak ada. Masukan sudah menempel pada teks query." : JSON.stringify(data.parameter);
  panel.querySelector(".row-count").textContent = data.galat ? "Galat SQL" : data.terpotong ? `${batas}+ baris` : `${data.jumlah} baris`;
  panel.querySelector(".timing").textContent = `${data.durasi_ms} ms`;
  const note = panel.querySelector(".result-message");
  note.classList.toggle("failed", Boolean(data.galat));
  note.textContent = data.galat || (data.terpotong ? `Hasil melebihi ${batas} baris. Hanya ${batas} baris pertama ditampilkan.` : data.jumlah ? "Query selesai. Hasil diambil langsung dari MySQL." : "Tidak ada kode mahasiswa yang cocok dengan seluruh nilai masukan ini.");
  const rows = data.baris.map((values) => {
    const tr = document.createElement("tr");
    if (values[1] === "BOCOR") tr.className = "leaked";
    for (const value of values) {
      const td = document.createElement("td");
      td.textContent = value === null ? "NULL" : String(value);
      tr.append(td);
    }
    return tr;
  });
  panel.querySelector("tbody").replaceChildren(...rows);
  panel.querySelector(".table-scroll").hidden = !rows.length;
}

async function bandingkan(event) {
  if (event) event.preventDefault();
  if (sibuk || !siap || !input.reportValidity()) return;
  const masukan = input.value;
  aturSibuk(true);
  pesan(requestError, "");
  proses.textContent = "Membaca hasil dari MySQL...";
  try {
    const data = await ambil("/api/bandingkan", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ masukan }) });
    tampilkan("rentan", data.rentan, data.batas_tampil);
    tampilkan("aman", data.aman, data.batas_tampil);
    proses.textContent = data.rentan.galat || data.aman.galat ? "Selesai dengan galat; baca pesan pada masing-masing versi." : "Perbandingan selesai.";
  } catch (error) {
    pesan(requestError, error.name === "AbortError" ? "Waktu tunggu habis. Periksa MySQL lalu coba lagi." : error.message);
    proses.textContent = "Hasil baru belum tersedia. Periksa koneksi lalu ulangi pencarian.";
    for (const panel of Object.values(panels)) {
      panel.querySelector(".row-count").textContent = "Belum tersedia";
      panel.querySelector(".result-message").textContent = "Permintaan terakhir gagal. Hasil sebelumnya sudah dihapus.";
      panel.querySelector("tbody").replaceChildren();
      panel.querySelector(".table-scroll").hidden = true;
      panel.querySelector(".sql").textContent = "Hasil belum tersedia untuk permintaan terakhir.";
      panel.querySelector(".params").textContent = "-";
      panel.querySelector(".timing").textContent = "";
    }
  } finally {
    aturSibuk(false);
  }
}

async function periksaKoneksi(awal = false) {
  periksa.disabled = true;
  tombol.disabled = true;
  status.textContent = "Memeriksa koneksi...";
  status.className = "";
  pesan(koneksiError, "");
  try {
    const data = await ambil("/api/status");
    siap = data.siap;
    if (siap) {
      status.textContent = `Terhubung / ${data.jumlah_baris} baris dalam view`;
      status.className = "ready";
      proses.textContent = "Koneksi siap.";
    } else {
      status.textContent = "MySQL belum terhubung";
      proses.textContent = "Periksa koneksi MySQL sebelum mencari.";
      pesan(koneksiError, `${data.pesan} Periksa WAMP, DB_PASSWORD pada .env proyek, dan penyiapan database/schema.sql serta database/roles.sql.`);
    }
  } catch (error) {
    siap = false;
    status.textContent = "Server demo tidak merespons";
    pesan(koneksiError, "Server demo belum dapat dijangkau. Periksa terminal tempat jalankan.py sedang berjalan.");
  } finally {
    periksa.disabled = false;
    tombol.disabled = !siap;
  }
  if (awal && siap) await bandingkan();
}

document.querySelector("#skenario").addEventListener("change", (event) => {
  const data = contoh[event.target.value];
  input.value = data.nilai;
  document.querySelector("#catatan-skenario").textContent = data.catatan;
  if (siap) form.requestSubmit();
});
input.addEventListener("input", () => {
  for (const radio of document.querySelectorAll('[name="skenario"]')) radio.checked = false;
  document.querySelector("#catatan-skenario").textContent = "Masukan bebas untuk percobaan pada data sintetik lab.";
});
form.addEventListener("submit", bandingkan);
periksa.addEventListener("click", () => periksaKoneksi());
document.querySelector("#catatan-skenario").textContent = contoh.biasa.catatan;
periksaKoneksi(true);
