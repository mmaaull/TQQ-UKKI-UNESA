# Rekap Nilai TQQ Akbar UNESA

Aplikasi rekap nilai TQQ Akbar UNESA menggunakan frontend Next.js dan backend
FastAPI. Setelah mengunggah file master peserta dan file nilai, pengguna
memilih rekap berdasarkan Prodi atau Kode Kelas PAI. Excel final berisi satu
sheet per kelompok yang dipilih, dengan peserta diurutkan berdasarkan NIM.
Variasi penulisan nama Prodi yang sangat mirip disatukan dalam jenjang yang
sama; Prodi S1 dan D4 tetap dibuat pada sheet terpisah.
Data Bermasalah mencocokkan NIM dengan master sebagai acuan identitas. Baris
nilai dengan NIM berbeda, NIM duplikat, kolom identitas kosong, komponen nilai
kosong, dan nilai di luar rentang dilaporkan terpisah agar mudah diperbaiki.

## Prasyarat

- Python 3.12+
- Node.js 20+

## Backend FastAPI

Instal dependency dan jalankan untuk development:

```powershell
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

API tersedia di `http://localhost:8000` dan Swagger di
`http://localhost:8000/docs`.

### Environment backend

Salin `backend/.env.example` sebagai referensi konfigurasi deployment. Sistem
deployment harus menyediakan environment variable berikut:

```text
CORS_ORIGINS=https://app.example.com
```

Untuk development, default CORS mengizinkan `http://localhost:3000` dan
`http://127.0.0.1:3000`. Pada production, gunakan origin frontend publik yang
spesifik dan dipisahkan koma bila lebih dari satu.

Jalankan production server, misalnya:

```powershell
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```

Pada localhost sesi disimpan di memori. Di Vercel, set `SESSION_STORE=blob` dan
hubungkan **private Vercel Blob store** ke project API. Sesi dapat digunakan
selama 24 jam; Vercel Cron menghapus Blob kedaluwarsa setiap hari.

## Deploy seluruh aplikasi di Vercel (branch `deploy`)

Gunakan **satu repo GitHub, dua project Vercel**. Vercel tidak membaca perubahan
lokal; branch `deploy` harus sudah di-push ke GitHub. Pada **kedua** project,
pilih **Settings → Environments → Production → Branch Tracking** lalu set
production branch ke `deploy`. Jika masih `main`, push ke `deploy` hanya membuat
Preview deployment.

1. **Project API:** impor repo dan biarkan Root Directory pada root repo, Framework
   Preset **FastAPI**. Entry point `backend.app.main:app` dan Python 3.12 sudah
   ditentukan di `pyproject.toml` dan `.python-version`. `vercel.json` mengatur
   cron pembersihan. Buat store lewat **Storage → Blob**, pilih **Private**, lalu
   hubungkan ke project API untuk environment Production (tambahkan Preview bila
   ingin menguji branch preview). Jangan gunakan store Public untuk data peserta.
2. Di **Environment Variables project API**, isi:
   `SESSION_STORE=blob`, `CRON_SECRET=<nilai acak panjang>`, dan
   `CORS_ORIGINS=https://nama-frontend.vercel.app`. URL CORS harus tepat tanpa
   `/` di akhir. Koneksi Blob menyediakan kredensial otomatis melalui OIDC atau
   token dari Vercel; jangan taruh kredensial di Git.
3. **Project frontend:** impor repo yang sama dengan Root Directory `frontend`
   dan Framework Preset **Next.js**. Di Environment Variables isi
   `NEXT_PUBLIC_API_URL=https://nama-api.vercel.app` dan
   `BACKEND_API_URL=https://nama-api.vercel.app` (tanpa `/api` di akhir).
   Perubahan `NEXT_PUBLIC_API_URL` memerlukan redeploy frontend.
   `frontend/vercel.json` menetapkan preset Next.js untuk project ini. Jika log
   build masih menyebut `FASTAPI_ENTRYPOINT_NOT_FOUND`, periksa Root Directory
   dan branch deployment; build tersebut belum menggunakan folder `frontend`
   dari branch `deploy`.
4. Setelah URL kedua project diketahui, sesuaikan `CORS_ORIGINS` pada project API
   dan redeploy API. Periksa `https://nama-api.vercel.app/api/health` lalu uji
   unggah dan unduh melalui frontend. Jika memakai domain preview, tambahkan
   origin preview yang tepat ke `CORS_ORIGINS`.

Karena file diunggah ke Function API dan responsnya kembali lewat Function,
**total tiap request dan respons dibatasi 4,5 MB pada konfigurasi standar
Vercel**. Untuk file Excel lebih besar, alur upload dan download harus dipindah
ke transfer Blob langsung dan dites dengan data riil. Proses Excel juga harus
selesai dalam batas durasi dan memori Function pada paket Vercel yang dipakai.
Sesi di Blob bisa diakses dari Function yang berbeda, tetapi tautan sesi hanya
berlaku 24 jam.

## Frontend Next.js

```powershell
cd frontend
Copy-Item .env.example .env.local
npm ci
npm run dev
```

Untuk localhost atau berbagi lewat satu tunnel ngrok, kosongkan
`NEXT_PUBLIC_API_URL` dan arahkan `BACKEND_API_URL` ke backend lokal
(`http://127.0.0.1:8000`). Next.js meneruskan permintaan `/api/*` ke backend,
sehingga browser pengguna mengakses frontend dan API melalui domain yang sama.
Jalankan backend di port 8000, frontend di port 3000, lalu arahkan ngrok ke
port 3000. Periksa `https://<domain-ngrok>/api/health`; hasil yang benar ialah
`{"status":"ok"}`. Mulai ulang Next.js setelah mengubah `.env.local`.
Untuk deployment dengan API publik terpisah, isi `NEXT_PUBLIC_API_URL` dengan
URL API publik sebelum build frontend.

### Production build frontend

```powershell
cd frontend
npm ci
npm run build
npm run start
```

## Verifikasi

```powershell
python tests/baseline/verify_baseline.py
python tests/baseline/verify_fastapi_integration.py
python tests/baseline/verify_vercel_sessions.py
cd frontend
npm run build
```

Antarmuka sebelum migrasi disimpan sebagai arsip di `legacy/` dan tidak
digunakan oleh aplikasi utama.
