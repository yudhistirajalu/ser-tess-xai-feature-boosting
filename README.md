# Speech Emotion Recognition pada TESS: Replikasi XAI Feature Boosting & Generalisasi Lintas Penutur

Project mata kuliah **Pengolahan Sinyal**, Program Studi Sains Data, Universitas Sebelas Maret.

Repositori ini mereplikasi metode Nfissi dkk. (2024), *Unveiling hidden factors: explainable AI for feature boosting
in speech emotion recognition* (Applied Intelligence 54, 7046–7069), pada dataset TESS. Metode itu lalu dibandingkan
dengan empat pendekatan lain pada evaluasi yang lebih ketat, yaitu penutur dan kata uji yang tidak pernah dilihat saat
pelatihan.

**Artikel:** [`artikel/artikel_IEEE_SER_TESS.pdf`](artikel/artikel_IEEE_SER_TESS.pdf) (format IEEE, bahasa Inggris,
5 halaman) · **Progress mingguan:** [`docs/progress.md`](docs/progress.md)

## Ringkasan

1. **Replikasi berhasil, tetapi klaim peningkatannya tidak.** Akurasi uji 99,64% ± 0,36 (paper 99,4%). Namun tanpa
   feature boosting pun hasilnya 99,64%.
2. **Split acak TESS terlalu mudah.** Semua metode mendapat 98–100%. Skor turun 33–75 poin bila penutur dan kata uji
   belum pernah dilihat.
3. **wav2vec 2.0 + normalisasi per penutur paling baik pada penutur baru:** 66,6% vs 39,2% untuk metode paper
   (+27,4 poin, paired t-test p < 0,001, unggul di 10 dari 10 fold).

## Hasil Utama

UAR (*unweighted average recall*, akurasi makro) dalam %, rata-rata ± sd 10 fold. Tebakan acak = 14,3%. Sumber:
[`03_hasil_analisis.ipynb`](03_hasil_analisis.ipynb), `outputs/03_hasil_analisis/ringkasan_per_metode.csv`.

| Kode | Pendekatan | Protokol A: split acak 80/10/10 (protokol paper) | Protokol B: penutur & kata baru |
|---|---|---|---|
| M0a | paper: 90 fitur + Extra Trees (tanpa boosting) | 99,6 ± 0,4 | 42,4 ± 6,7 |
| **M0b** | **paper: VRC + PCA + QDA (baseline)** | 99,2 ± 0,5 | **39,2 ± 12,9** |
| M0b+SN | paper + normalisasi per penutur | 99,3 ± 0,4 | 55,0 ± 8,8 |
| P1 | eGeMAPS + SVM | 98,8 ± 0,7 | 23,9 ± 2,4 |
| P1+SN | eGeMAPS + SVM + normalisasi per penutur | 98,4 ± 0,9 | 51,4 ± 3,1 |
| P2 | CNN pada log-Mel spectrogram | 99,6 ± 0,4 | 47,1 ± 7,0 |
| P3 | wav2vec 2.0 + regresi logistik | 100,0 ± 0,1 | 64,0 ± 1,6 |
| **P3+SN** | **wav2vec 2.0 + regresi logistik + normalisasi per penutur (terbaik)** | 100,0 ± 0,0 | **66,6 ± 5,0** |

![UAR per fold](artikel/gambar/fig1_boxplot_uar.png)

*UAR per fold untuk 8 metode. Setiap titik adalah satu fold, belah ketupat menandai rata-rata. Biru: baseline (M0b);
oranye: metode terbaik (P3+SN). Rentang sumbu-y kedua panel berbeda.*

### Temuan

1. **Feature boosting tidak memberi peningkatan.** M0b vs M0a: −0,3 poin (A, p = 0,15) dan −3,1 poin (B, p = 0,26).
2. **Normalisasi per penutur** sangat membantu fitur handcrafted (eGeMAPS +27,5 poin, fitur paper +15,8 poin), tetapi
   tidak signifikan pada wav2vec 2.0 (+2,6 poin, p = 0,07). Keunggulan metode terbaik terutama berasal dari
   representasi wav2vec 2.0.
3. **Validasi pada penutur yang sama terlalu optimis.** Skor CV di penutur latih 94–100% untuk semua metode dan semua
   nilai hyperparameter, sedangkan skor pada penutur baru 22–69%.
4. **Kesalahan tersisa didominasi happy ↔ surprise** (39% kesalahan metode terbaik); recall *happy* hanya 4%.

### Kurva validasi setiap metode

![Kurva validasi](artikel/gambar/fig2_validation_curves.png)

*Protokol B, rata-rata ± sd 10 fold. Sumbu-x adalah hyperparameter utama tiap metode. Abu-abu putus-putus: UAR data
latih; biru: CV 5-fold di penutur latih (skor yang dipakai untuk tuning); oranye: UAR pada penutur baru. Garis titik
hitam menandai nilai yang dipakai di eksperimen utama. Sumber: [`03b_visualisasi.ipynb`](03b_visualisasi.ipynb).*

### Confusion matrix (protokol B)

![Confusion matrix](artikel/gambar/fig3_confusion_B.png)

*10 fold digabung (2.800 ujaran), dinormalisasi per baris (%).*

Gambar lain (boxplot F1, selisih per fold terhadap baseline, UAR per arah, confusion matrix 8 metode, recall per
emosi, kurva validasi per metode) ada di [`outputs/03_visualisasi/`](outputs/03_visualisasi/).

## Metode

| Kode | Yang diubah | Representasi | Classifier |
|---|---|---|---|
| M0a | – (referensi) | 90 fitur handcrafted (Praat + librosa) | Extra Trees |
| M0b | – (baseline paper) | 90 fitur → VRC (23 kombinasi) → PCA (46 fitur) | QDA |
| P1 | fitur | 88 fitur eGeMAPSv02 (openSMILE) | SVM RBF |
| P2 | arsitektur | log-Mel spectrogram 64 × 301 | CNN 2-D (98 ribu parameter) |
| P3 | representasi pra-latih | wav2vec 2.0 base beku, rata-rata waktu per layer (768 dimensi) | regresi logistik |
| +SN | pra-pemrosesan | z-score setiap fitur per penutur, tanpa label | sama dengan metode asal |

- **Protokol A** mengikuti paper: split acak stratified 80/10/10, diulang dengan 10 seed.
- **Protokol B** menguji generalisasi: latih pada satu aktris, uji pada aktris lain dengan kata yang tidak ada di data
  latih. 200 kata dibagi ke 5 kelompok × 2 arah (OAF→YAF, YAF→OAF) = 10 fold.
- **Uji statistik**: paired t-test pada UAR per fold, koreksi Holm, dan corrected resampled t-test Nadeau–Bengio.

## Isi Repositori

```
.
├── 01_replikasi.ipynb           Minggu 1 · replikasi end-to-end metode paper (93 fitur → VRC + PCA → 14 model → SHAP)
├── 02_pembanding.ipynb          Minggu 2 · rancangan & eksperimen awal 4 pendekatan pembanding (40 run)
├── 03_hasil_analisis.ipynb      Minggu 3 · 10 fold per protokol (160 run), paired t-test, analisis kesalahan, model
├── 03b_visualisasi.ipynb        Minggu 3 · boxplot, confusion matrix, kurva validasi setiap metode
├── artikel/                     Minggu 4 · artikel format IEEE (.pdf, .docx) + gambar
├── docs/
│   ├── progress.md              ringkasan progress per minggu
│   ├── log_eksperimen.md        log semua run, environment, masalah teknis & solusinya
│   ├── tabel_perbandingan.md    paper vs replikasi (14 model × 2 tabel)
│   └── rancangan_eksperimen.md  diagram alur, tabel konfigurasi, kriteria evaluasi
├── features/                    fitur hasil ekstraksi (CSV): 93 fitur paper dan 88 fitur eGeMAPS
├── models/                      artefak model terbaik (wav2vec 2.0 + regresi logistik, dengan/tanpa SN)
├── outputs/                     tabel, gambar, log per run, dan prediksi tiap notebook
│   ├── 01_replikasi/
│   ├── 02_pembanding/
│   ├── 03_hasil_analisis/
│   └── 03_visualisasi/
├── referensi/
│   └── run_kaggle_R1.ipynb      run replikasi awal di Kaggle (R1 pada log eksperimen)
├── scripts/
│   ├── download_tess.py         unduh TESS dari rilis resmi + verifikasi MD5
│   └── predict.py               prediksi emosi dari file .wav memakai artefak model
├── requirements.txt             environment notebook 01 (Python 3.8, versi sama dengan kode penulis)
└── requirements-pembanding.txt  environment notebook 02, 03, 03b, dan scripts/ (Python 3.11)
```

## Menjalankan Ulang

### 1. Environment

```bash
pip install uv
uv venv --python 3.8 .venv-replikasi
uv pip install --python .venv-replikasi -r requirements.txt
uv venv --python 3.11 .venv-pembanding
uv pip install --python .venv-pembanding -r requirements-pembanding.txt
```

Di Windows, bila librosa berhenti dengan `LLVM ERROR: Symbol not found: __svml_cosf8_ha`, set
`NUMBA_DISABLE_INTEL_SVML=1` (notebook 02, 03, 03b, dan `scripts/` sudah melakukannya).

### 2. Data

```bash
.venv-pembanding/Scripts/python scripts/download_tess.py      # ke data/TESS (281 MB)
```

### 3. Notebook (urut)

| Notebook | Kernel | Waktu di laptop (i5-1235U, CPU) | Menghasilkan |
|---|---|---|---|
| `01_replikasi.ipynb` | `.venv-replikasi` | ±55 menit (ekstraksi fitur ±25 menit) | `features/tess_feature_set_*.csv`, `outputs/01_replikasi/` |
| `02_pembanding.ipynb` | `.venv-pembanding` | ±47 menit (embedding wav2vec 2.0 ±17 menit) | `features/egemaps_tess.csv`, `logmel_tess.npy`, `wav2vec2_base_tess.npy`, `outputs/02_pembanding/` |
| `03_hasil_analisis.ipynb` | `.venv-pembanding` | ±2 jam (CNN ±90% dari waktu) | `outputs/03_hasil_analisis/`, `models/` |
| `03b_visualisasi.ipynb` | `.venv-pembanding` | ±5 menit | `outputs/03_visualisasi/` |

Cache `features/*.npy` (log-Mel 103 MB, wav2vec 2.0 56 MB) tidak disertakan karena ukurannya; keduanya dibuat ulang
oleh `02_pembanding.ipynb`. Notebook 02 dan 03 mendukung uji kode cepat dengan variabel lingkungan `SER_QUICK=1`
(subset kecil data). Notebook 03 dan 03b melanjutkan run yang terhenti (`RESUME = True`).

## Artefak Model & Inferensi

| File | Model | Pakai bila |
|---|---|---|
| `models/p3_wav2vec2_lr.joblib` | wav2vec 2.0 base (beku, layer 3) + StandardScaler + regresi logistik | satu atau sedikit rekaman |
| `models/p3sn_wav2vec2_lr.joblib` | sama, embedding dinormalisasi per penutur (**model terbaik**) | ≥ 10 rekaman dari penutur yang sama, berisi campuran emosi |
| `models/model_info.json` | layer, hyperparameter, skor evaluasi, versi library | – |

```bash
.venv-pembanding/Scripts/python scripts/predict.py rekaman.wav
.venv-pembanding/Scripts/python scripts/predict.py "penutur_baru/*.wav" --speaker-norm --output hasil.csv
```

Batasan penggunaan:

- Model dilatih hanya pada TESS: dua aktris berbahasa Inggris, emosi diperankan, satu kalimat pembawa
  ("Say the word ___"). Akurasi pada rekaman lain bisa jauh lebih rendah daripada angka di atas.
- Normalisasi per penutur (`--speaker-norm`) menghitung rata-rata dan simpangan baku dari rekaman yang diberikan.
  Rekaman itu harus berasal dari satu penutur dan berisi **campuran** emosi. Bila semua rekaman berisi emosi yang
  sama, normalisasi ikut menghapus ciri emosinya.

## Data & Lisensi

- **TESS**: Dupuis, K., & Pichora-Fuller, M. K. (2010). *Toronto Emotional Speech Set (TESS)*. Borealis,
  [doi:10.5683/SP2/E8H2MF](https://doi.org/10.5683/SP2/E8H2MF), lisensi CC BY-NC 4.0. Audio tidak disertakan di
  repositori; fitur di `features/` adalah turunan data tersebut dan hanya untuk keperluan non-komersial.
- **Paper acuan** tidak disertakan (hak cipta penerbit): <https://doi.org/10.1007/s10489-024-05536-5>. Kode penulis:
  <https://github.com/alaaNfissi/Unveiling-Hidden-Factors-Explainable-AI-for-Feature-Boosting-in-Speech-Emotion-Recognition>.
- **wav2vec 2.0 base**: `facebook/wav2vec2-base` (Hugging Face), diunduh otomatis saat dipakai.

## Penulis

| Nama | NIM |
|---|---|
| Yudhistira Jalu Herlambang | L0223048 |
| Irfan Adi Nugroho | L0223019 |
| Rizqi Akbar Makarim | L0223039 |

Program Studi Sains Data, Fakultas Teknologi Informasi dan Sains Data, Universitas Sebelas Maret · Mata kuliah
Pengolahan Sinyal, Semester 7
