# Progress Project Pengolahan Sinyal: Minggu 1–4

- **Topik:** *Speech Emotion Recognition* (SER) dengan XAI Feature Boosting pada dataset TESS
- **Paper acuan:** Nfissi, A., Bouachir, W., Bouguila, N., & Mishara, B. (2024). *Unveiling hidden factors:
  explainable AI for feature boosting in speech emotion recognition.* Applied Intelligence, 54, 7046–7069.
- **Penulis:** Yudhistira Jalu Herlambang (L0223048), Irfan Adi Nugroho (L0223019), Rizqi Akbar Makarim (L0223039)

## Ringkasan

| Minggu | Target | Status | Hasil utama |
|---|---|---|---|
| 1 | Replikasi baseline | selesai | akurasi test **99,64% ± 0,36** (paper 99,4%); run Kaggle dan run lokal identik untuk 26 dari 28 baris tabel |
| 2 | Metode pembanding | selesai (rancangan + eksperimen awal) | 4 pendekatan × 2 protokol (40 run); lintas speaker: metode paper **43,0%**, terbaik wav2vec 2.0 + normalisasi per speaker **67,2%** |
| 3 | Hasil & analisis | selesai | 160 run (10 fold per protokol); lintas penutur & kata: metode paper **39,2%**, terbaik **66,6%** (+27,4 poin, paired t-test p < 0,001) |
| 4 | Artikel + repositori | selesai | artikel format IEEE bahasa Inggris, 5 halaman (`artikel/`); repositori dengan README, skrip, dan artefak model |

---

## Minggu 1 – Replikasi Baseline

| Tugas | Status | Bukti |
|---|---|---|
| Jalankan pipeline referensi end-to-end | ✅ | [`01_replikasi.ipynb`](../01_replikasi.ipynb): ekstraksi 93 fitur dari audio → 90 fitur → 14 model → VRC + PCA → SHAP → feedback, dijalankan ulang penuh di laptop (55,5 menit) |
| Catat metrik (akurasi / F1, latensi) | ✅ | Bagian 11 (akurasi, recall, precision, F1), Bagian 13 (latensi ekstraksi & inferensi) |
| Dokumentasikan deviasi (library, hardware, preprocessing) | ✅ | Bagian 15 notebook: tabel deviasi A–E |
| `requirements.txt` | ✅ | [`requirements.txt`](../requirements.txt): Python 3.8, versi sama dengan repo penulis; terbukti bisa dipasang di Windows |
| Log eksperimen | ✅ | [`log_eksperimen.md`](log_eksperimen.md) (lintas run) + `outputs/01_replikasi/log_eksperimen.csv` (per seed) |
| Tabel perbandingan | ✅ | [`tabel_perbandingan.md`](tabel_perbandingan.md): paper vs run Kaggle vs run lokal, 14 model × 2 tabel |

**Hasil.**

| Ukuran | Paper | Replikasi |
|---|---|---|
| Fitur awal (Extra Trees) | 95,8% | 99,61% (CV) · 99,76% (test) |
| Feature boosting, model terbaik | 99,4% (ET) | 99,09% (CV) · 99,29% (test), QDA |
| Metode lengkap: akurasi / F1 test | 99,4% / 99,4% | **99,64% ± 0,36 / 99,64%** |
| Efek feature boosting | +3,6 poin | 0 poin (uji t: p = 1,0) |
| Latensi | – | ekstraksi 1,6 s/file (didominasi Praat), inferensi < 30 ms/sampel |

**Deviasi utama.**

- Data: TESS rilis resmi Borealis (MD5 diverifikasi). Ditemukan satu nama file typo dan satu file 96 kHz.
- Sample rate: kode repo memakai 24,4 / 22,05 kHz, sedangkan paper menulis 16 kHz.
- Parameter: 3 seed (paper 10) dan 1 iterasi feature boosting (paper sampai konvergen).
- Nama fitur di paper tidak sesuai dengan kode. Contoh: `*_fft` sebenarnya mewakili durasi ucapan.
- Hardware: QDA dan LightGBM pada fitur awal sedikit berbeda antara Linux (Kaggle) dan Windows (lokal).

---

## Minggu 2 – Metode Pembanding

| Tugas | Status | Bukti |
|---|---|---|
| Pilih ≥ 2 pendekatan berbeda (arsitektur, fitur, optimasi) | ✅ | 4 pendekatan: **P1** fitur eGeMAPS + SVM, **P2** arsitektur CNN log-Mel, **P3** fitur pretrained wav2vec 2.0, **P4** optimasi normalisasi per speaker |
| Rancangan eksperimen: diagram alur | ✅ | [`rancangan_eksperimen.md`](rancangan_eksperimen.md) §3, `outputs/02_pembanding/diagram_alur_eksperimen.png` |
| Tabel konfigurasi | ✅ | `rancangan_eksperimen.md` §4, `outputs/02_pembanding/tabel_konfigurasi.csv` |
| Kriteria evaluasi (akurasi makro, F1, confusion matrix) | ✅ | `rancangan_eksperimen.md` §6: UAR (= akurasi makro), F1 makro, confusion matrix, McNemar, latensi |
| `02_pembanding.ipynb` | ✅ | [`02_pembanding.ipynb`](../02_pembanding.ipynb): implementasi + eksperimen awal 40 run (5 split × 8 varian) |

**Rancangan singkat.**

- Semua pendekatan memakai data dan data test yang sama.
- **Protokol A** = protokol paper: split acak 80/10/10, 3 seed, test identik dengan Minggu 1.
- **Protokol B** = lintas speaker: latih di satu penutur, uji di penutur lain. Protokol ini ditambahkan karena pada
  protokol A semua metode mentok di ±99%.
- Metrik utama UAR (akurasi makro), ditambah F1 makro, confusion matrix, uji McNemar, dan latensi.

**Hasil awal (UAR, %).**

| Kode | Pendekatan | Kategori | Protokol A | Protokol B | vs metode paper (B, McNemar) |
|---|---|---|---|---|---|
| M0b | Metode paper: VRC + PCA + QDA | referensi | 99,5 | **43,0** | – |
| P1 | eGeMAPS + SVM | fitur | 98,5 | 24,0 | lebih buruk |
| P2 | CNN log-Mel | arsitektur | 99,4 | 42,7 | tidak berbeda (p = 0,81) |
| P3 | wav2vec 2.0 + Logistic Regression | fitur pretrained | 100,0 | 64,5 | lebih baik |
| P4 → M0b+SN | metode paper + normalisasi per speaker | optimasi | 99,5 | 59,0 | lebih baik |
| P4 → P1+SN | eGeMAPS + normalisasi per speaker | optimasi | 98,1 | 51,6 | lebih baik |
| P4 → P3+SN | wav2vec 2.0 + normalisasi per speaker | optimasi | 100,0 | **67,2** | lebih baik |

**Temuan.**

1. Pada protokol paper, semua pendekatan setara (98–100%). Split acak TESS terlalu mudah untuk membedakan metode.
2. Pada penutur baru, metode paper turun ke 43%. Penyebabnya fitur prosodi yang bergantung pada penutur, bukan
   feature boosting (tanpa boosting 41%).
3. Normalisasi per speaker adalah optimasi termurah dengan efek terbesar untuk fitur handcrafted: +16 poin untuk
   metode paper, +28 poin untuk eGeMAPS.
4. wav2vec 2.0 paling general, dan ekstraksinya tetap ±5× lebih cepat daripada fitur paper (318 vs 1.588 ms/file).
5. Kesalahan yang tersisa didominasi happy ↔ surprise, pola yang sama dengan Minggu 1.

**Rencana berikutnya (usulan).**

- 10 seed dan iterasi feature boosting > 1.
- Dataset multi-penutur (RAVDESS) dengan validasi *leave-one-speaker-out*.
- Fine-tuning ringan wav2vec 2.0.
- Augmentasi untuk CNN.
- Analisis kesalahan happy ↔ surprise.

---

## Minggu 3 – Hasil & Analisis

| Tugas | Status | Bukti |
|---|---|---|
| Jalankan eksperimen terbaik, bandingkan dengan baseline | ✅ | [`03_hasil_analisis.ipynb`](../03_hasil_analisis.ipynb): P3+SN (terbaik Minggu 2) vs M0b (metode paper) + 6 pendekatan lain, 10 fold per protokol (160 run) |
| Uji signifikansi (paired t-test) | ✅ | Bagian 9: paired t-test antar fold, 95% CI, d_z, koreksi Holm, corrected resampled t-test (`uji_paired_ttest.csv`, `uji_perbandingan_utama.csv`) |
| Visualisasi: confusion matrix, boxplot, kurva validasi | ✅ | notebook terpisah [`03b_visualisasi.ipynb`](../03b_visualisasi.ipynb): boxplot UAR/F1 per fold, selisih per fold vs baseline, UAR per arah; confusion matrix 8 metode dan baseline vs terbaik (protokol A & B); recall per emosi; **kurva validasi setiap metode** (X = hyperparameter utama tiap metode, plus epoch CNN dan layer wav2vec 2.0). Gambar di `outputs/03_visualisasi/` |
| Tabel hasil lintas metode & fold | ✅ | `outputs/03_hasil_analisis/tabel_uar_per_fold.csv`, `tabel_f1_per_fold.csv`, `hasil_per_fold.csv` (log 160 run) |
| Artefak model | ✅ | `models/p3sn_wav2vec2_lr.joblib`, `models/p3_wav2vec2_lr.joblib`, `models/model_info.json` + `scripts/predict.py` |

**Perubahan rancangan dari Minggu 2.**

- Protokol A: 3 → **10 seed** (sesuai paper).
- Protokol B: 2 arah → **10 fold**. Kata TESS dibagi ke 5 kelompok, lalu model diuji pada penutur lain dan kata yang
  tidak ada di data latih (2 arah × 5 kelompok).
- Konfigurasi dan grid hyperparameter kedelapan varian identik dengan Minggu 2.

**Hasil (UAR, %, rata-rata ± sd 10 fold).**

| Kode | Pendekatan | Protokol A | Protokol B | Paired t-test vs M0b (B) |
|---|---|---|---|---|
| M0a | paper tanpa boosting | 99,6 ± 0,4 | 42,4 ± 6,7 | tidak berbeda (p_Holm = 0,33) |
| **M0b** | **paper (baseline)** | 99,2 ± 0,5 | **39,2 ± 12,9** | – |
| M0b+SN | paper + normalisasi per penutur | 99,3 ± 0,4 | 55,0 ± 8,8 | lebih baik (p_Holm = 0,020) |
| P1 | eGeMAPS + SVM | 98,8 ± 0,7 | 23,9 ± 2,4 | lebih buruk (p_Holm = 0,009) |
| P1+SN | eGeMAPS + normalisasi | 98,4 ± 0,9 | 51,4 ± 3,1 | lebih baik (p_Holm = 0,038) |
| P2 | CNN log-Mel | 99,6 ± 0,4 | 47,1 ± 7,0 | tidak berbeda (p_Holm = 0,33) |
| P3 | wav2vec 2.0 + LR | 100,0 ± 0,1 | 64,0 ± 1,6 | lebih baik (p_Holm < 0,001) |
| **P3+SN** | **wav2vec 2.0 + LR + normalisasi (terbaik)** | 100,0 ± 0,0 | **66,6 ± 5,0** | **lebih baik (p_Holm < 0,001), 10/10 fold** |

**Temuan.**

1. **Eksperimen terbaik vs baseline:** +27,4 poin pada penutur & kata baru, 95% CI [21,3; 33,5], p < 0,001, tetap
   signifikan dengan koreksi Nadeau–Bengio. Pada protokol paper hanya +0,75 poin (100% vs 99,25%).
2. **Feature boosting paper tidak terbukti membantu:** M0b vs M0a −0,3 poin (A) dan −3,1 poin (B), tidak signifikan.
3. **Koreksi atas Minggu 2:** normalisasi per penutur pada wav2vec 2.0 **tidak signifikan** (+2,6 poin, p = 0,07;
   menang 5, kalah 4 fold). Keunggulan eksperimen terbaik berasal dari representasi wav2vec 2.0. Untuk fitur
   handcrafted, normalisasi tetap sangat membantu (eGeMAPS +27,5, fitur paper +15,8 poin).
4. **Kesalahan:** happy ↔ surprise mencakup 39% kesalahan metode terbaik; recall *happy* hanya 4%. Normalisasi
   menukar emosi: *sad* +25 poin, *happy* −31 poin.
5. **Kurva validasi:** skor CV di penutur latih 94–100% untuk semua metode dan semua nilai X, sedangkan skor pada
   penutur baru 22–69%. CV pada penutur yang sama tidak bisa dipakai memilih hyperparameter. Layer 3 wav2vec 2.0
   terpilih karena urutan, padahal layer tengah memberi hingga 76,8% pada penutur lain; P3+SN memakai C = 0,01
   (66,6%), padahal C = 10 memberi 68,5%. Nilai-nilai ini dibaca dari data uji, sehingga baru bisa dipilih secara sah
   dengan validasi lintas penutur.

---

## Minggu 4 – Artikel & Repositori

| Tugas | Status | Bukti |
|---|---|---|
| Artikel singkat 4–6 halaman, IMRaD ringkas | ✅ | [`artikel/artikel_IEEE_SER_TESS.pdf`](../artikel/artikel_IEEE_SER_TESS.pdf) + `.docx`: format konferensi IEEE, bahasa Inggris, 5 halaman. Bagian: Introduction, Materials and Methods, Results and Discussion, Conclusion |
| Tabel metrik utama | ✅ | Table III (UAR & F1, 8 metode × 2 protokol) + Table IV (paired t-test) |
| Diskusi kesalahan | ✅ | Subbab III-E + Fig. 3 (confusion matrix) |
| Kurva validasi & pemilihan model | ✅ | Subbab III-D + Fig. 2 (kurva validasi setiap metode) |
| Keterbatasan | ✅ | Subbab III-G (5 poin) |
| Repositori kode | ✅ | repositori ini: [`README.md`](../README.md), notebook 01–03b, `scripts/`, `requirements*.txt`, `docs/` |
| Artefak model | ✅ | `models/` (64 KB per model) + `scripts/predict.py`, diuji dari file audio |

Struktur repositori dan cara menjalankan ulang ada di [`README.md`](../README.md).
