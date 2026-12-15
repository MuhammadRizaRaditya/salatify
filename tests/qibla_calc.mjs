import assert from 'node:assert/strict';
import {
  bearingKiblat,
  haversineKm,
  dms,
  formatDMS,
  arahAngin16,
  normalizeAngle,
  angleDiff,
  cariRashdul,
  posisiMatahari,
  zonaDariBujur,
  formatDerajat,
} from '../web/static/js/qibla-calc.js';

const PEKALONGAN = { lat: -6.9415, lon: 109.6650 };

// --- Bearing ---
let b = bearingKiblat(PEKALONGAN.lat, PEKALONGAN.lon);
console.log('Pekalongan bearing:', b.toFixed(4));
assert.ok(Math.abs(b - 294.67) < 0.6, `bearing Pekalongan ${b.toFixed(2)} dekat 294.67`);

const d = dms(b);
console.log('Pekalongan DMS:', d.d, '°', d.m, "'", d.s, '"');
assert.equal(d.d, 294);
assert.equal(d.m, 40);

assert.equal(formatDMS(0), '0° 00′ 00″');
assert.equal(formatDMS(294.6722), '294° 40′ 20″');

// --- Jarak ---
const jarak = haversineKm(PEKALONGAN.lat, PEKALONGAN.lon);
console.log('Pekalongan ke Kaaba:', jarak.toFixed(1), 'km');
assert.ok(Math.abs(jarak - 8237) < 5, `jarak ${jarak.toFixed(1)} dekat 8237 km`);

// --- Arah mata angin 16 ---
assert.equal(arahAngin16(b), 'Barat barat laut');
assert.equal(arahAngin16(0), 'Utara');
assert.equal(arahAngin16(90), 'Timur');
assert.equal(arahAngin16(180), 'Selatan');
assert.equal(arahAngin16(270), 'Barat');

// --- Normalisasi & selisih ---
assert.equal(normalizeAngle(370), 10);
assert.equal(normalizeAngle(-10), 350);
assert.equal(angleDiff(10, 350), 20);
assert.equal(angleDiff(350, 10), -20);

// --- Zona waktu ---
assert.deepEqual(zonaDariBujur(106.8), { offset: 7, label: 'WIB' });
assert.deepEqual(zonaDariBujur(115.0), { offset: 8, label: 'WITA' });
assert.deepEqual(zonaDariBujur(135.0), { offset: 9, label: 'WIT' });

// --- Rashdul Pekalongan 15-12-2026 ---
const rash = cariRashdul('2026-12-15', PEKALONGAN.lat, PEKALONGAN.lon, 7, b);
console.log('Rashdul:', JSON.stringify(rash));
assert.ok(rash.found, 'rashdul harus ditemukan: ' + rash.alasan);
assert.equal(rash.waktu.substring(0, 2), '08', `jam rashdul ${rash.waktu} dekat 08:20`);
const menit = Number(rash.waktu.substring(3, 5));
assert.ok(menit >= 15 && menit <= 25, `menit rashdul ${menit} dekat 20`);
assert.ok(rash.tinggiMatahari > 35 && rash.tinggiMatahari < 45, `tinggi ${rash.tinggiMatahari.toFixed(1)} dekat 40.2`);

// --- Posisi Matahari sarat (akurasi range) ---
const p = posisiMatahari(new Date(Date.UTC(2026, 11, 15, 1, 20, 0)), -6.2, 106.8);
assert.ok(p.dec < 0 && p.dec > -25, 'deklinasi Desember harus negatif');
assert.ok(p.alt >= -90 && p.alt <= 90);

console.log('SEMUA UJI QIBLA CALC LULUS');
