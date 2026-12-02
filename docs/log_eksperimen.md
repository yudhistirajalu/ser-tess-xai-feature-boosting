# Log Eksperimen

Project Pengolahan Sinyal: *Speech Emotion Recognition* pada TESS, replikasi Nfissi et al. (2024).
Setiap run dicatat dengan tanggal, environment, konfigurasi, hasil, dan catatan. Log per seed/run dalam format CSV
ada di folder output masing-masing notebook.

## Daftar Run

| Run | Tanggal | Notebook | Environment | Konfigurasi | Hasil utama | Status |
|---|---|---|---|---|---|---|
| R1 | Okt 2026 (sebelum 29 Okt) | [`referensi/run_kaggle_R1.ipynb`](../referensi/run_kaggle_R1.ipynb) | Kaggle CPU (Linux), Python 3.8.20 | 3 seed, `MAX_ITER = 1`, CSV fitur dari dataset input Kaggle | test: baseline 99,64% ± 0,36; boosting 99,64% ± 0,36 | selesai |
| R2 | 5 Nov 2026, 07:53–08:49 | `01_replikasi.ipynb` | lokal: Intel Core i5-1235U, 12 thread, 15,7 GB RAM, Windows 11, Python 3.8.20 (`requirements.txt`) | sama dengan R1, plus ekstraksi ulang 93 fitur dari audio TESS rilis resmi (Borealis) | identik dengan R1 untuk 26 dari 28 baris Tabel 2–3; ringkasan akhir sama persis | selesai |
| R3 | 5 Nov 2026 | `02_pembanding.ipynb` (`SER_QUICK=1`) | lokal, Python 3.11.7 (`requirements-pembanding.txt`) | uji kode: 140 file, 1 seed, CNN 2 epoch | semua sel jalan tanpa error (setelah 2 perbaikan, lihat bawah) | selesai |
| R4 | 5 Nov 2026, 08:50–09:37 | `02_pembanding.ipynb` | lokal, Python 3.11.7 | 5 split × 8 pendekatan = 40 run | protokol A: semua 98,1–100%; protokol B: metode paper 43,0%, terbaik wav2vec 2.0 + normalisasi per speaker 67,2% | selesai |
| R5 | 18 Nov 2026 | `03_hasil_analisis.ipynb` (`SER_QUICK=1`) | lokal, Python 3.11.7 | uji kode: 280 file (20 kata), 6 fold, CNN 2 epoch | semua sel jalan tanpa error | selesai |
| R6 | 18 Nov 2026 22:59 – 19 Nov 2026 05:54 | `03_hasil_analisis.ipynb` | lokal, Python 3.11.7 | 20 fold (A: 10 seed; B: 2 arah × 5 kelompok kata) × 8 pendekatan = 160 run | protokol A: 98,4–100%; protokol B: metode paper 39,2%, terbaik P3+SN 66,6% (+27,4 poin, p < 0,001) | selesai |
| R7 | 19 Nov 2026 | `03_hasil_analisis.ipynb` (`RESUME`) | lokal, Python 3.11.7 | eksekusi ulang: 20 fold dimuat dari CSV, grafik diperbaiki, artefak model dilatih | hasil identik dengan R6 | selesai |
| R8 | 26 Nov 2026 | `03b_visualisasi.ipynb` | lokal, Python 3.11.7 | boxplot, confusion matrix, dan kurva validasi setiap metode (protokol B, 10 fold) | CV penutur latih 94–100% untuk semua nilai X, uji penutur baru 22–69% | selesai |
| R9 | 19–26 Nov 2026 | `artikel/` | – | draf IMRaD bahasa Indonesia, lalu artikel format IEEE bahasa Inggris | artikel IEEE 5 halaman | selesai |

## R1 · Replikasi di Kaggle

- **Data**: CSV fitur `irpanadi/ekstraksi-fitur-klasifikasi-emosi`, audio `irpanadi/tess-dataset`.
- **Waktu**: ±8,6 menit per seed, total 25,6 menit (ekstraksi dilewati).
- **Tanggal**: tidak tercatat di notebook. Environment memuat paket bertanggal 23 Okt 2026 dan file notebook
  bertanggal 29 Okt 2026.

| Seed | Baseline (ET) CV / val / test | Boosting (QDA) CV / val / test | Kombinasi lolos α | PC relevan → fitur |
|---|---|---|---|---|
| 1234 | 99,55 / 100 / 100 | 99,55 / 99,64 / 99,29 | 162 | 39 → 61 |
| 1235 | 99,73 / 99,29 / 99,29 | 99,15 / 98,21 / 99,64 | 162 | 39 → 58 |
| 1236 | 99,69 / 99,29 / 99,64 | 99,29 / 99,29 / 100 | 176 | 37 → 58 |

## R2 · Replikasi Lokal (End-to-End)

- **Data**: TESS rilis resmi, Borealis doi:10.5683/SP2/E8H2MF (2.800 file, 281 MB, MD5 tiap file diverifikasi),
  disusun ke 14 folder emosi di `data/TESS/`.
- **Ekstraksi**: 93 fitur, ±25,5 menit dengan 12 proses paralel. Set 1 (Praat) ±20 menit, set 2 ±3 menit, set 3
  ±3 menit.
- **Algorithm 1**: 14,0 / 6,9 / 6,4 menit per seed. Seed 1234 lebih lambat karena saat itu CPU dipakai bersama R3.
- **Output**: `outputs/01_replikasi/` (`log_eksperimen.csv`, `latensi.csv`, `tabel_perbandingan_paper.csv`,
  `environment.json`, gambar, model).

| Seed | Baseline (ET) CV / val / test | Boosting (QDA) CV / val / test | Kombinasi lolos α | PC relevan → fitur |
|---|---|---|---|---|
| 1234 | 99,55 / 100 / 100 | 99,55 / 99,64 / 99,29 | 162 | 39 → 61 |
| 1235 | 99,73 / 99,29 / 99,29 | 99,15 / 98,21 / 99,64 | 162 | 39 → **59** |
| 1236 | 99,69 / 99,29 / 99,64 | 99,29 / 99,29 / 100 | 176 | 37 → **60** |

**Perbandingan R1 vs R2.**

- Skor di atas sama persis antara kedua run.
- Pada Tabel 2–3 (14 model × 2), yang berbeda hanya dua baris di fitur awal:
  - QDA: CV 94,72% → 93,12%. Fiturnya sangat kolinear, sehingga sensitif terhadap aritmetika floating-point Linux
    vs Windows.
  - LightGBM: CV 99,29% → 99,27%, test sama.
- Jumlah fitur hasil feedback SHAP berbeda ±1–2 karena `KernelExplainer` memakai sampling acak. Model akhir tidak
  terpengaruh karena `MAX_ITER = 1`.

**Latensi (R2)**

| Komponen | Waktu |
|---|---|
| Ekstraksi 93 fitur | 1.588 ms/file (set 1 Praat 1.347 ms, set 2 185 ms, set 3 56 ms) |
| Inferensi ET (90 fitur) | 0,05 ms/sampel (batch) · 7,4 ms (1 sampel) |
| Inferensi boosting (23 PCA + QDA) | 0,13 ms/sampel (batch) · 28,7 ms (1 sampel) |

## R4 · Metode Pembanding (Run Penuh)

- **Waktu**: total 46,6 menit.
  - Ekstraksi: eGeMAPS 109 s, log-Mel 17 s, wav2vec 2.0 1.042 s.
  - 40 eksperimen: 26,5 menit, termasuk 5 run CNN masing-masing 127–478 s.
- **Cek konsistensi**: data test protokol A identik dengan R2 untuk ketiga seed. M0b seed 1234 = 99,29%, sama dengan
  R2.
- **Output**: `outputs/02_pembanding/`.
  - `hasil_per_run.csv`: log per run (40 baris).
  - `tabel_ringkasan.csv`, `uji_mcnemar.csv`, `latensi.csv`.
  - `pred_*.csv`: prediksi test per split.
  - Gambar.

UAR (akurasi makro) dalam %. Protokol A: rata-rata ± sd 3 seed. Protokol B: rata-rata 2 arah.

| Kode | Pendekatan | UAR A | UAR B | OAF→YAF | YAF→OAF | McNemar B vs M0b | Ekstraksi ms/file |
|---|---|---|---|---|---|---|---|
| M0a | Paper: 90 fitur + ET (tanpa boosting) | 99,8 ± 0,2 | 41,2 | 32,9 | 49,5 | lebih buruk (p = 0,04) | 1588 |
| M0b | Paper: VRC + PCA + QDA (metode paper) | 99,5 ± 0,2 | **43,0** | 29,4 | 56,6 | referensi | 1588 |
| M0b+SN | Paper + normalisasi per speaker | 99,5 ± 0,5 | 59,0 | 61,8 | 56,3 | lebih baik (p < 0,001) | 1588 |
| P1 | eGeMAPS + SVM | 98,5 ± 0,2 | 24,0 | 20,9 | 27,1 | lebih buruk (p < 0,001) | 66 |
| P1+SN | eGeMAPS + SVM + normalisasi per speaker | 98,1 ± 0,7 | 51,6 | 50,6 | 52,6 | lebih baik (p < 0,001) | 66 |
| P2 | CNN log-Mel | 99,4 ± 0,7 | 42,7 | 55,1 | 30,3 | tidak berbeda signifikan (p = 0,81) | 12 |
| P3 | wav2vec 2.0 + LR | 100,0 ± 0,0 | 64,5 | 63,8 | 65,1 | lebih baik (p < 0,001) | 318 |
| P3+SN | wav2vec 2.0 + LR + normalisasi per speaker | 100,0 ± 0,0 | **67,2** | 62,5 | 71,9 | lebih baik (p < 0,001) | 318 |

**Hyperparameter terpilih (CV 5-fold).**

| Pendekatan | Hyperparameter |
|---|---|
| M0b | `reg_param = 0,01` di kelima split |
| P1 | C = 100, γ = 0,001 (4 dari 5 split) |
| P2 | epoch terbaik 5–19 |
| P3 | **layer 3** di kelima split (C 0,01–0,1) |

Layer 3 adalah kandidat terendah di grid. Layer yang lebih awal (0–2) layak dicoba berikutnya.

**Catatan.**

- Protokol B hanya punya 2 penutur, sehingga hasilnya bervariasi besar antar arah. Contoh: CNN 55,1% vs 30,3%.
- Statistik normalisasi per speaker untuk penutur uji diambil dari rekamannya sendiri tanpa label. Ini asumsi
  transduktif yang dicatat di notebook Bagian 10.

## R6 · Hasil & Analisis (Run Penuh)

- **Waktu**: tercatat 415 menit, tetapi laptop tertidur ±5 jam saat seed 1240 (23:45 → 04:57). Waktu komputasi
  efektif ±1 jam 50 menit.
  - Fold protokol A: 5–11 menit (CNN median 419 s).
  - Fold protokol B: 2–4,5 menit (CNN median 160 s).
  - Kurva validasi per layer: 260 titik, ±2 menit.
- **Cek konsistensi**: data test seed 1234–1236 identik dengan R2/R4. Skor metode non-CNN seed 1234 sama persis
  dengan R4.
- **Output**: `outputs/03_hasil_analisis/`.
  - `hasil_per_fold.csv`: log 160 run.
  - `tabel_uar_per_fold.csv`, `tabel_f1_per_fold.csv`, `ringkasan_per_metode.csv`.
  - `uji_paired_ttest.csv`, `uji_perbandingan_utama.csv`.
  - `recall_per_emosi_B.csv`, `pasangan_tertukar_B.csv`, `uar_per_arah_B.csv`.
  - `kurva_cnn.csv`, `kurva_validasi_layer.csv`.
  - `pred_<fold>.csv` dan 6 gambar.
- **Artefak (R7)**: `models/p3_wav2vec2_lr.joblib` (layer 3, C = 0,1) dan `models/p3sn_wav2vec2_lr.joblib`
  (layer 3, C = 0,01), dilatih pada 2.800 rekaman.

| Kode | UAR A | UAR B | Paired t-test vs M0b (B) |
|---|---|---|---|
| M0a | 99,57 ± 0,41 | 42,36 ± 6,72 | +3,14; p_Holm = 0,33 |
| M0b | 99,25 ± 0,52 | 39,21 ± 12,92 | – |
| M0b+SN | 99,29 ± 0,41 | 54,96 ± 8,84 | +15,75; p_Holm = 0,020 (NB p = 0,079) |
| P1 | 98,82 ± 0,72 | 23,86 ± 2,43 | −15,36; p_Holm = 0,009 |
| P1+SN | 98,36 ± 0,89 | 51,39 ± 3,07 | +12,18; p_Holm = 0,038 (NB p = 0,131) |
| P2 | 99,61 ± 0,43 | 47,11 ± 7,02 | +7,89; p_Holm = 0,33 |
| P3 | 99,96 ± 0,11 | 64,04 ± 1,55 | +24,82; p_Holm < 0,001 |
| P3+SN | 100,00 ± 0,00 | 66,64 ± 5,02 | +27,43; p_Holm < 0,001 (NB p < 0,001) |

**Catatan.**

- Efek normalisasi per penutur pada wav2vec 2.0 (P3+SN vs P3) **tidak signifikan**: +2,61 poin, p = 0,073.
  Ini mengoreksi R4, yang menyimpulkan "lebih baik" dengan uji McNemar pada prediksi gabungan.
- Skor CV pemilihan layer wav2vec 2.0 jenuh di 1,000 untuk semua kandidat. Layer 3 terpilih karena urutannya pertama
  di grid (lihat kurva validasi per layer di notebook 03 Bagian 10 dan `03b_visualisasi.ipynb`).

## R8 · Visualisasi & Kurva Validasi Setiap Metode

- **Notebook**: `03b_visualisasi.ipynb`. Boxplot, confusion matrix, dan recall per emosi dibaca dari hasil R6
  (angkanya identik). Kurva validasi dihitung baru.
- **Kurva validasi**: untuk setiap metode, X = hyperparameter utamanya. M0a `max_depth` (8 nilai), M0b dan M0b+SN
  `reg_param` (8 nilai), P1 dan P1+SN `C` (6 nilai), P3 dan P3+SN `C` (6 nilai, layer 3). Untuk P2 (epoch) dan layer
  wav2vec 2.0 dipakai kurva dari R6.
- **Komputasi**: 48 nilai X × 10 fold × 6 fit (data latih penuh + 5 split CV) = 2.880 fit, ±3 menit.
- **Output**: `outputs/03_visualisasi/` (17 gambar + `kurva_validasi_metode.csv`, 3.360 baris).
- **Temuan**: skor CV di penutur latih 94–100% untuk semua metode dan semua nilai X, sedangkan skor pada penutur baru
  22–69%. CV pada penutur yang sama tidak bisa dipakai memilih hyperparameter. Contoh: P3+SN memakai C = 0,01
  (66,6%), padahal C = 10 memberi 68,5%. Nilai terbaik ini dibaca dari data uji, jadi hanya dibahas sebagai
  keterbatasan, tidak diklaim sebagai hasil.

## R9 · Artikel (Minggu 4)

- Draf pertama: IMRaD bahasa Indonesia, 6 halaman (19 Nov 2026).
- Versi akhir: `artikel/artikel_IEEE_SER_TESS.pdf` dan `.docx`, format konferensi IEEE bahasa Inggris (A4, dua kolom),
  5 halaman, 4 tabel, 3 gambar, 4 persamaan, 15 referensi. Subbab baru *Validation Curves and Model Selection*
  memuat hasil R8.
- Semua angka di artikel dibaca langsung dari CSV `outputs/01_replikasi`, `02_pembanding`, `03_hasil_analisis`, dan
  `03_visualisasi`.

## Masalah Teknis & Solusi

| No | Masalah | Penyebab | Solusi |
|---|---|---|---|
| 1 | Data TESS dan CSV fitur tidak ada di laptop; tidak ada kredensial Kaggle | dataset hanya di Kaggle | unduh rilis resmi dari Borealis (publik, CC BY-NC 4.0), verifikasi MD5, susun ke 14 folder kanonik |
| 2 | Nama file `OA_bite_neutral.wav` | typo di rilis resmi | dimasukkan ke folder `OAF_neutral` (penutur ditentukan dari folder) |
| 3 | `OAF_food_fear.wav` direkam 96 kHz, file lain 24,4 kHz | rekaman asli | dibiarkan, dicatat sebagai deviasi (Praat memakai sample rate asli) |
| 4 | `PicklingError` saat ekstraksi paralel | `parselmouth.praat.call` adalah objek C (PyCapsule) yang tidak bisa di-pickle | `call` dibungkus fungsi Python biasa; nilai fitur tidak berubah |
| 5 | `uv` memasang `python-dateutil 3.0.0`, `packaging 26.2` | versi terbaru lolos batasan dependensi | dikunci ke versi environment Kaggle di `requirements.txt` |
| 6 | openSMILE gagal di-import | `pyarrow` terbaru mewajibkan NumPy 2 | `pyarrow==18.1.0` di `requirements-pembanding.txt` |
| 7 | `LLVM ERROR: Symbol not found: __svml_cosf8_ha` (librosa/numba crash) | DLL Intel SVML lama di `PATH` Windows (`C:\Program Files (x86)\Common Files\Intel\Shared Files\cpp\bin\Intel64`) | `NUMBA_DISABLE_INTEL_SVML=1` di sel pertama `02_pembanding` dan hapus cache numba lama |
| 8 | Run R6 terhenti ±5 jam di tengah malam | laptop masuk mode tidur saat tidak dipakai | `RESUME = True` di notebook 03 (hasil disimpan per fold, tidak ada yang hilang); sisa run dijaga dengan `SetThreadExecutionState` agar laptop tidak tidur |
| 9 | `predict.py --speaker-norm` pada 12 rekaman yang semuanya *sad* memberi prediksi acak | z-score per penutur mengurangkan rata-rata penutur; bila semua rekaman berisi emosi yang sama, rata-rata itu adalah ciri emosinya | skrip mewajibkan ≥ 10 rekaman dan mendokumentasikan syarat campuran emosi; dicatat sebagai keterbatasan di artikel |
