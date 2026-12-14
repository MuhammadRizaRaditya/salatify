# =======================
# SALATIFY - Jalankan Semua Aplikasi Lokal
# =======================

# Tutup server lama jika masih berjalan
try {
    taskkill /F /IM "uvicorn.exe" 2>$null
} catch {}

# Set environment untuk development
$env:SALATIFY_ENV = "development"
$env:DATABASE_URL = "sqlite:///./salatify_web.db"

# Jalankan backend FastAPI di port 8080 (dipilih karena port 8000 bisa sudah digunakan)
Write-Host "=> Memulai Backend FastAPI di http://127.0.0.1:8080" -ForegroundColor Green
Write-Host "=> Halaman website akan diakses melalui http://127.0.0.1:8080/web/qibla.html" -ForegroundColor Yellow
Write-Host "=> Tekan CTRL+C di jendela ini untuk menghentikan server" -ForegroundColor DarkGray

# Jalankan uvicorn di background
$proc = Start-Process python -ArgumentList "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8080" -PassThru -WindowStyle Hidden

# Buka browser ke halaman utama
Start-Sleep -Seconds 3
Write-Host "=> Membuka browser..." -ForegroundColor Cyan
Start-Process "http://127.0.0.1:8080/web/index.html"

# Tampilkan informasi tambahan
Write-Host ""
Write-Host "=== URL YANG DAPAT DIAKSES ===" -ForegroundColor White
Write-Host "1. Halaman Utama (Landing):      http://127.0.0.1:8080/web/index.html" -ForegroundColor Gray
Write-Host "2. Kompas Kiblat (Qibla):        http://127.0.0.1:8080/web/qibla.html" -ForegroundColor Gray
Write-Host "3. API Documentation (Swagger):  http://127.0.0.1:8080/docs" -ForegroundColor Gray
Write-Host "4. Health Check:                 http://127.0.0.1:8080/health" -ForegroundColor Gray
Write-Host "5. Qibla Bearing API:            http://127.0.0.1:8080/api/qibla/hitung_kiblat" -ForegroundColor Gray
Write-Host ""
Write-Host "=== CATATAN ===" -ForegroundColor White
Write-Host "Pastikan port 8080 tidak digunakan aplikasi lain" -ForegroundColor DarkGray
Write-Host "Untuk port 8000: jalankan manual di terminal PowerShell" -ForegroundColor DarkGray
Write-Host "Login default: hasan/password123 atau luqman/password123" -ForegroundColor DarkGray
Write-Host "Pengguna tamu: akses /auth/guest" -ForegroundColor DarkGray