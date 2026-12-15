/* SALATIFY — Perhitungan arah kiblat & posisi Matahari (murni di browser, tanpa API) */

/** Titik referensi Ka'bah, Makkah. */
const KAABAH = { lat: 21.4225, lon: 39.8262 };

const DEG = Math.PI / 180;
const RAD = 180 / Math.PI;

export function toRad(d) { return d * DEG; }
export function toDeg(r) { return r * RAD; }

/** Normalisasi sudut ke [0, 360). */
export function normalizeAngle(deg) {
  const d = ((deg % 360) + 360) % 360;
  return d;
}

/** Selisih sudut terpendek a - b dalam (-180, 180]. */
export function angleDiff(a, b) {
  let d = normalizeAngle(a - b);
  if (d > 180) d -= 360;
  return d;
}

/**
 * Bearing awal great-circle dari titik 1 ke titik 2 (derajat dari Utara, searah jarum jam).
 */
export function bearingKiblat(lat1, lon1, lat2 = KAABAH.lat, lon2 = KAABAH.lon) {
  const phi1 = toRad(lat1);
  const phi2 = toRad(lat2);
  const dLon = toRad(lon2 - lon1);
  const x = Math.sin(dLon) * Math.cos(phi2);
  const y = Math.cos(phi1) * Math.sin(phi2) - Math.sin(phi1) * Math.cos(phi2) * Math.cos(dLon);
  return normalizeAngle(toDeg(Math.atan2(x, y)));
}

/** Jarak haversine antara dua titik (km). */
export function haversineKm(lat1, lon1, lat2 = KAABAH.lat, lon2 = KAABAH.lon) {
  const R = 6371.0088;
  const p1 = toRad(lat1);
  const p2 = toRad(lat2);
  const dp = toRad(lat2 - lat1);
  const dl = toRad(lon2 - lon1);
  const a = Math.sin(dp / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) ** 2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

/** Derajat menit detik. */
export function dms(deg) {
  const d = normalizeAngle(deg);
  const dd = Math.floor(d);
  const mf = (d - dd) * 60;
  const mm = Math.floor(mf);
  const ss = Math.round((mf - mm) * 60);
  return { d: dd, m: mm, s: ss };
}

/** Format DMS: 294° 40' 04". */
export function formatDMS(deg) {
  const { d, m, s } = dms(deg);
  return `${d}° ${String(m).padStart(2, '0')}′ ${String(s).padStart(2, '0')}″`;
}

/** 16 arah mata angin dalam Bahasa Indonesia. */
export function arahAngin16(deg) {
  const nama = [
    'Utara', 'Utara timur laut', 'Timur laut', 'Timur timur laut',
    'Timur', 'Timur selatan', 'Tenggara', 'Selatan tenggara',
    'Selatan', 'Selatan barat', 'Barat daya', 'Barat barat daya',
    'Barat', 'Barat barat laut', 'Barat laut', 'Utara barat',
  ];
  const i = Math.floor((normalizeAngle(deg) + 11.25) / 22.5) % 16;
  return nama[i];
}

/** Singkatan arah untuk label kompas. */
export function singkatanArah(deg) {
  const s = [
    'U', 'UTL', 'TL', 'TTL',
    'T', 'TS', 'TG', 'STG',
    'S', 'SB', 'BD', 'BBD',
    'B', 'BBL', 'BL', 'UB',
  ];
  const i = Math.floor((normalizeAngle(deg) + 11.25) / 22.5) % 16;
  return s[i];
}

/**
 * Zona waktu Indonesia dari bujur (WIB/WITA/WIT).
 * meridian standar: WIB 105°, WITA 120°, WIT 135°; batas zona 112.5° dan 127.5°.
 */
export function zonaDariBujur(lon) {
  const offset = lon < 112.5 ? 7 : lon < 127.5 ? 8 : 9;
  return { offset, label: offset === 7 ? 'WIB' : offset === 8 ? 'WITA' : 'WIT' };
}

/** Format jam:menit lokal. */
export function formatHM(date) {
  return String(date.getUTCHours()).padStart(2, '0') + ':' + String(date.getUTCMinutes()).padStart(2, '0');
}

/* ----------------------------- Posisi Matahari ----------------------------- */

/**
 * Posisi Matahari aproksimasi astronomi (Almanach-ish, error ~0.1 derajat).
 * Input: Date (detik dianggap UTC), lat, lon derajat.
 * Output: { ra, dec, az, alt, gmst, lst, raDeg, decDeg } semua derajat.
 * az: derajat dari Utara searah jarum jam. alt: derajat di atas ufuk.
 */
export function posisiMatahari(when, lat, lon) {
  const ms = when.getTime();
  const jd = 2440587.5 + ms / 86400000;
  const T = (jd - 2451545.0) / 36525;

  const L0 = 280.46646 + 36000.77085 * T; // derajat
  const g = 357.52911 + 35999.05029 * T - 0.0001537 * T * T;
  const e = 0.016708634 - 0.000042037 * T - 0.0000001267 * T * T;
  const C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * Math.sin(toRad(g))
    + (0.019993 - 0.000101 * T) * Math.sin(2 * toRad(g))
    + 0.000290 * Math.sin(3 * toRad(g));
  const lambda = L0 + C; // longitud Matahari sebenar
  const nu = g + C;
  const eps0 = 23.439291 - 0.0130042 * T - 0.000000164 * T * T + 0.000000504 * T * T * T;
  const omega = 125.04 - 1934.136 * T;
  const eps = eps0 + 0.00256 * Math.cos(toRad(omega)); // ekliptik sebenar

  const sl = Math.sin(toRad(lambda));
  const cl = Math.cos(toRad(lambda));
  const ce = Math.cos(toRad(eps));
  const se = Math.sin(toRad(eps));

  const ra = toDeg(Math.atan2(ce * sl, cl)); // senja kanan, derajat [0,360)
  const dec = toDeg(Math.asin(se * sl)); // deklinasi

  // GMST (derajat) pada waktu itu (aproksimasi Almanach)
  const gmst = (280.46061837 + 360.98564736629 * (jd - 2451545.0)
    + 0.000387933 * T * T - T * T * T / 38710000);
  const lst = normalizeAngle(gmst + lon);
  let H = lst - ra;
  H = ((H + 180) % 360) - 180; // jam langit, (-180,180]

  const phi = toRad(lat);
  const d = toRad(dec);
  const h = toRad(H);
  const sinAlt = Math.sin(phi) * Math.sin(d) + Math.cos(phi) * Math.cos(d) * Math.cos(h);
  const alt = toDeg(Math.asin(Math.max(-1, Math.min(1, sinAlt))));

  const cosAlt = Math.cos(toRad(alt));
  const sinAz = (-Math.sin(h) * Math.cos(d)) / Math.max(1e-9, cosAlt);
  const cosAz = (Math.sin(d) - sinAlt * Math.sin(phi)) / Math.max(1e-9, cosAlt * Math.cos(phi));
  let az = toDeg(Math.atan2(sinAz, cosAz));
  az = normalizeAngle(az);

  return { ra, dec, az, alt, gmst: normalizeAngle(gmst), lst, H };
}

/**
 * Cari rashdul kiblat pada tanggal lokal di zona offset (jam UTC+offset).
 * Varinda setiap menit selama 24 jam lokal; azimut Matahari = azimut kiblat + 180,
 * dan Matahari di atas ufuk.
 * localDate: 'YYYY-MM-DD' waktu lokal zona lokasi.
 * return { found, waktu (ISO lokal), jam, tanggal, derajatMatahari, arahMatahari,
 *   tinggiMatahari, selisih, menitDariSetengahMalam } atau { found: false, alasan }.
 */
export function cariRashdul(localDate, lat, lon, offset, bearing) {
  const target = normalizeAngle(bearing + 180);
  const [y, mo, d] = localDate.split('-').map(Number);
  const start = Date.UTC(y, mo - 1, d, 0, 0, 0); // 00:00 lokal -> ms UTC (date treated as UTC then shifted)
  // Detik offset: waktu lokal = UTC + offset jam => UTC = lokal - offset
  const baseUtc = start - offset * 3600 * 1000;

  let best = null;
  for (let m = 0; m < 24 * 60; m++) {
    const utcMs = baseUtc + m * 60000;
    const when = new Date(utcMs);
    const p = posisiMatahari(when, lat, lon);
    if (p.alt <= 0) continue; // di bawah ufuk
    const selisih = Math.abs(angleDiff(p.az, target));
    if (best === null || selisih < best.selisih) {
      best = { m, selisih, alt: p.alt, az: p.az };
    }
  }

  if (!best || best.selisih > 2.0) {
    return { found: false, alasan: 'Tidak ada rashdul pada tanggal ini (coba tanggal lain).' };
  }

  const utcMs = baseUtc + best.m * 60000;
  const lokal = new Date(utcMs + offset * 3600 * 1000);
  return {
    found: true,
    waktu: formatHM(lokal),
    jam: lokal.getUTCHours(),
    menit: lokal.getUTCMinutes(),
    tanggal: localDate,
    derajatMatahari: best.az,
    arahMatahari: arahAngin16(best.az),
    tinggiMatahari: best.alt,
    selisih: best.selisih,
    zone: zonaDariBujur(lon),
  };
}

/** Format derajat dengan satu desimal + °. */
export function formatDerajat(deg) {
  return normalizeAngle(deg).toFixed(2) + '°';
}

export { KAABAH };
