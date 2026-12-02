# Rancangan Eksperimen Minggu 2: Metode Pembanding

Project Pengolahan Sinyal: *Speech Emotion Recognition* (SER) pada dataset TESS. Referensi:
Nfissi et al. (2024), *Unveiling hidden factors: explainable AI for feature boosting in speech emotion recognition*,
Applied Intelligence 54, 7046–7069. Implementasi: [`02_pembanding.ipynb`](../02_pembanding.ipynb).

## 1. Latar Belakang

Replikasi Minggu 1 ([`01_replikasi.ipynb`](../01_replikasi.ipynb)) menunjukkan dua hal:

1. Pada protokol paper (split acak 80/10/10), akurasi test sudah **≈ 99,6%** dengan maupun tanpa feature
   boosting. Dengan 280 data test, satu kesalahan bernilai 0,36 poin, sehingga metode sulit dibedakan.
2. TESS hanya berisi **dua penutur** (OAF 64 tahun dan YAF 26 tahun). Pada split acak, penutur yang sama muncul di
   data latih dan data uji.

Karena itu setiap pendekatan dievaluasi dengan dua protokol: protokol paper (A) dan protokol **lintas speaker** (B).

## 2. Pertanyaan & Hipotesis

| No | Pertanyaan | Hipotesis awal |
|---|---|---|
| Q1 | Apakah pendekatan lain bisa menyamai metode paper pada protokol paper? | Ya: semua pendekatan ≥ 97% pada protokol A |
| Q2 | Seberapa baik tiap pendekatan bekerja pada penutur baru? | Semua turun tajam pada protokol B; wav2vec 2.0 turun paling sedikit |
| Q3 | Apakah normalisasi per speaker mengurangi penurunan itu? | Ya, terutama untuk fitur handcrafted (pitch, intensitas) |

## 3. Diagram Alur

![Diagram alur eksperimen](../outputs/02_pembanding/diagram_alur_eksperimen.png)

```mermaid
flowchart TD
    D["Data TESS<br/>2.800 file · 7 emosi · 2 penutur"] --> A["Protokol A · acak 80/10/10<br/>3 seed, split sama dengan 01_replikasi"]
    D --> B["Protokol B · lintas speaker<br/>latih OAF → uji YAF, latih YAF → uji OAF"]
    A & B --> M0["M0 · Referensi paper<br/>90 fitur → VRC + PCA → QDA"]
    A & B --> P1["P1 · Fitur<br/>eGeMAPS 88 fitur → SVM RBF"]
    A & B --> P2["P2 · Arsitektur<br/>log-Mel 64 × 301 → CNN 2D"]
    A & B --> P3["P3 · Pretrained<br/>wav2vec 2.0 → Logistic Regression"]
    M0 & P1 & P3 -.-> P4["P4 · Optimasi<br/>normalisasi per speaker"]
    M0 & P1 & P2 & P3 & P4 --> E["Evaluasi data test<br/>UAR · F1 makro · confusion matrix · McNemar · latensi"]
```

## 4. Tabel Konfigurasi

| Kode | Pendekatan | Kategori | Representasi input | Model | Hyperparameter yang dicari | Pelatihan |
|---|---|---|---|---|---|---|
| M0a | Paper: fitur awal | referensi | 90 fitur handcrafted (Praat + librosa) | Extra Trees | n_estimators ∈ {100, 300}; max_features ∈ {sqrt, log2} | 5-fold CV → refit |
| M0b | Paper: feature boosting | referensi | 90 fitur → VRC (23 kombinasi × 10 fitur) → PCA 2 PC/kombinasi = 46 fitur | QDA | reg_param ∈ {0; 0,01; 0,1} | 5-fold CV (VRC + PCA di-fit ulang per fold) → refit |
| P1 | eGeMAPS + SVM | fitur | 88 fitur eGeMAPSv02 (openSMILE, functionals per file) | SVM kernel RBF | C ∈ {1, 10, 100}; γ ∈ {scale, 0,01, 0,001} | 5-fold CV → refit |
| P2 | CNN log-Mel | arsitektur | log-Mel 64 band × 301 frame (16 kHz, window 25 ms, hop 10 ms, 50–8000 Hz) | CNN 2D: 4 × [Conv 3×3 → BN → ReLU → MaxPool], kanal 16-32-64-128, GAP, dropout 0,3 (98.295 parameter) | tetap: Adam lr 1e-3, weight decay 1e-4, batch 32, ≤ 40 epoch | train; early stopping UAR validation (patience 8); SpecAugment |
| P3 | wav2vec 2.0 + LR | fitur pretrained | wav2vec2-base beku, rata-rata waktu per layer → 768-d | Logistic Regression | layer ∈ {3, 6, 9, 12}; C ∈ {0,01; 0,1; 1} | 5-fold CV → refit |
| P4 (+SN) | Normalisasi per speaker | optimasi | z-score setiap fitur per penutur (statistik semua file penutur itu, tanpa label) | sama dengan metode asal (M0b, P1, P3) | sama dengan metode asal | sama dengan metode asal |

Alasan pemilihan:

- **P1** mengganti fitur buatan paper dengan set fitur standar affective computing yang terdokumentasi (Eyben et al., 2016).
- **P2** mengganti seluruh pipeline fitur dengan deep learning yang belajar langsung dari representasi
  waktu–frekuensi sinyal (STFT → filterbank mel → log).
- **P3** memakai representasi dari model pretrained self-supervised (Baevski et al., 2020) yang dilatih pada ratusan jam ucapan.
- **P4** adalah optimasi preprocessing yang menargetkan masalah utama hasil Minggu 1, yaitu ketergantungan pada penutur
  (Busso et al., 2013).

Semua pendekatan non-CNN mendapat anggaran tuning yang setara: grid kecil, 5-fold CV stratified pada data latih,
skor UAR. Kode lengkap ada di `02_pembanding.ipynb` (Bagian 6–10), dan tabelnya diekspor ke
`outputs/02_pembanding/tabel_konfigurasi.csv`.

## 5. Protokol Evaluasi

| Protokol | Train | Validation | Test | Pengulangan | Tujuan |
|---|---|---|---|---|---|
| **A · acak** (protokol paper) | 80% (2.240) | 10% (280) | 10% (280) | 3 seed (1234–1236); split identik dengan `01_replikasi` | sebanding dengan paper & replikasi |
| **B · lintas speaker** | 90% penutur latih (1.260) | 10% penutur latih (140) | 100% penutur lain (1.400) | 2 arah: OAF→YAF, YAF→OAF | generalisasi ke penutur baru |

- Metode non-CNN memakai train + validation sebagai data latih, dengan CV di dalamnya.
- CNN memakai validation untuk early stopping.
- Data test tidak pernah dipakai untuk memilih model, hyperparameter, atau epoch.
- Total run: 5 split × 8 varian = 40.

## 6. Kriteria Evaluasi

| Kriteria | Definisi | Peran |
|---|---|---|
| **UAR** (akurasi makro) | rata-rata recall per kelas: (1/7) Σₖ TPₖ / (TPₖ + FNₖ) | metrik utama; setiap emosi berbobot sama |
| **F1 makro** | rata-rata F1 per kelas: (1/7) Σₖ 2·Pₖ·Rₖ / (Pₖ + Rₖ) | metrik kedua |
| Akurasi (WA) | jumlah benar / total | pembanding dengan angka paper |
| **Confusion matrix** | baris = emosi asli, kolom = prediksi, dinormalisasi per baris (%) | analisis emosi yang tertukar |
| Uji **McNemar** | uji eksak berpasangan pada prediksi test yang sama, α = 0,05 (Dietterich, 1998) | signifikansi beda terhadap M0b |
| Latensi & waktu training | ms per file (ekstraksi + inferensi), detik per run | biaya komputasi |

**Aturan keputusan.** Pendekatan X dinilai lebih baik dari metode paper (M0b) bila UAR protokol B lebih tinggi
**dan** uji McNemar p < 0,05. Pada protokol A, selisih < 1 poin dianggap setara.

## 7. Status

Rancangan ini sudah dijalankan penuh: 40 run, 46,6 menit di CPU laptop.

- Hasil, confusion matrix, uji McNemar, dan latensi ada di `02_pembanding.ipynb` Bagian 12.
- Ringkasan ada di [`progress.md`](progress.md).
- Log per run ada di [`log_eksperimen.md`](log_eksperimen.md) (R4).

## 8. Referensi

- Baevski, A., Zhou, H., Mohamed, A., & Auli, M. (2020). wav2vec 2.0: A framework for self-supervised learning of speech representations. *NeurIPS 33*.
- Busso, C., Mariooryad, S., Metallinou, A., & Narayanan, S. (2013). Iterative feature normalization scheme for automatic emotion detection from speech. *IEEE Transactions on Affective Computing, 4*(4), 386–397.
- Dietterich, T. G. (1998). Approximate statistical tests for comparing supervised classification learning algorithms. *Neural Computation, 10*(7), 1895–1923.
- Dupuis, K., & Pichora-Fuller, M. K. (2010). *Toronto Emotional Speech Set (TESS)*. Borealis. doi:10.5683/SP2/E8H2MF.
- Eyben, F., Scherer, K. R., Schuller, B. W., et al. (2016). The Geneva Minimalistic Acoustic Parameter Set (GeMAPS) for voice research and affective computing. *IEEE Transactions on Affective Computing, 7*(2), 190–202.
- Nfissi, A., Bouachir, W., Bouguila, N., & Mishara, B. (2024). Unveiling hidden factors: explainable AI for feature boosting in speech emotion recognition. *Applied Intelligence, 54*, 7046–7069.
- Park, D. S., Chan, W., Zhang, Y., et al. (2019). SpecAugment: A simple data augmentation method for automatic speech recognition. *Interspeech 2019*.
