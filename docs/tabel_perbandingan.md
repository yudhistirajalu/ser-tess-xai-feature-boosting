# Tabel Perbandingan: Paper vs Replikasi (TESS)

Paper: Nfissi et al. (2024), *Applied Intelligence* 54, 7046–7069, Tabel 2, 3, dan 6 (TESS).
Replikasi: [`01_replikasi.ipynb`](../01_replikasi.ipynb), 3 seed (1234–1236), split stratified 80/10/10.

- **R1** = run Kaggle (output di [`referensi/run_kaggle_R1.ipynb`](../referensi/run_kaggle_R1.ipynb)).
- **R2** = run lokal, 5 Nov 2026 (notebook `01_replikasi.ipynb`, output di `outputs/01_replikasi/`).

Semua angka dalam %, rata-rata 3 seed.

## 1. Ringkasan

| Ukuran | Paper | R1 (Kaggle) | R2 (lokal) |
|---|---|---|---|
| Fitur awal, model terbaik (Extra Trees), akurasi | 95,8 | 99,61 (CV) · 99,76 (test) | 99,61 (CV) · 99,76 (test) |
| Feature boosting, model terbaik, akurasi | 99,4 (Extra Trees) | 99,09 (CV) · 99,29 (test), QDA | 99,09 (CV) · 99,29 (test), QDA |
| Metode lengkap: akurasi test | 99,4 | 99,64 ± 0,36 | 99,64 ± 0,36 |
| Metode lengkap: F1 test | 99,4 | 99,64 ± 0,36 | 99,64 ± 0,36 |
| Baseline (tanpa boosting): akurasi test | – | 99,64 ± 0,36 | 99,64 ± 0,36 |
| Peningkatan karena feature boosting | +3,6 poin | 0 poin (p = 1,0) | 0 poin (p = 1,0) |

**Kesimpulan.**

- Akurasi akhir paper berhasil direproduksi (99,64% vs 99,4%).
- Klaim bahwa feature boosting menaikkan akurasi tidak tereproduksi, karena baseline replikasi sudah 99,64%.
- Run Kaggle dan run lokal memberi angka yang sama untuk 26 dari 28 baris Tabel 2–3. Yang berbeda hanya QDA dan
  LightGBM pada fitur awal.

## 2. Tabel 2 Paper: Fitur Awal (90 fitur)

Kolom *R1 = R2?* bernilai "ya" bila CV dan test kedua run sama sampai 2 desimal.

| Model | Paper Acc | Paper F1 | R1 Kaggle: CV | R2 lokal: CV | R2 lokal: test | Δ test − paper | R1 = R2? |
|---|---|---|---|---|---|---|---|
| Extra Trees | 95,8 | 95,8 | 99,61 | 99,61 | **99,76** | +3,96 | ya |
| Random Forest | 94,6 | 94,5 | 99,24 | 99,24 | **99,52** | +4,92 | ya |
| Gradient Boosting | 94,3 | 94,3 | 99,20 | 99,20 | **99,17** | +4,87 | ya |
| Logistic Regression | 94,0 | 93,9 | 99,17 | 99,17 | **99,17** | +5,17 | ya |
| LightGBM | 95,0 | 94,7 | 99,29 | 99,27 | **99,05** | +4,05 | **tidak** |
| LDA | 92,9 | 92,9 | 99,21 | 99,21 | **98,93** | +6,03 | ya |
| KNN | 94,4 | 97,4 | 97,92 | 97,92 | **98,57** | +4,17 | ya |
| Ridge | 88,4 | 87,9 | 98,75 | 98,75 | **98,57** | +10,17 | ya |
| SVM (linear) | 91,6 | 91,6 | 97,89 | 97,89 | **98,10** | +6,50 | ya |
| Decision Tree | 92,9 | 92,1 | 94,03 | 94,03 | **94,76** | +1,86 | ya |
| QDA | 83,2 | 82,0 | 94,72 | 93,12 | **92,98** | +9,78 | **tidak** |
| Naive Bayes | 85,4 | 85,2 | 92,07 | 92,07 | **91,31** | +5,91 | ya |
| AdaBoost | 51,7 | 45,4 | 50,12 | 50,12 | **57,86** | +6,16 | ya |
| Dummy | 14,6 | 3,7 | 14,29 | 14,29 | **14,29** | −0,31 | ya |

## 3. Tabel 3 Paper: Feature Boosting (VRC + PCA, 46 PC)

| Model | Paper Acc | Paper F1 | R1 Kaggle: CV | R2 lokal: CV | R2 lokal: test | Δ test − paper | R1 = R2? |
|---|---|---|---|---|---|---|---|
| QDA | 98,6 | 98,6 | 99,09 | 99,09 | **99,29** | +0,69 | ya |
| KNN | 22,9 | 21,6 | 98,08 | 98,08 | **98,81** | +75,91 | ya |
| LightGBM | 99,0 | 99,0 | 98,41 | 98,41 | **98,81** | −0,19 | ya |
| Extra Trees | 99,4 | 99,4 | 98,41 | 98,41 | **98,69** | −0,71 | ya |
| Logistic Regression | 14,5 | 3,7 | 98,15 | 98,15 | **98,57** | +84,07 | ya |
| Gradient Boosting | 98,6 | 98,7 | 98,12 | 98,12 | **98,33** | −0,27 | ya |
| LDA | 98,5 | 98,5 | 98,57 | 98,57 | **98,33** | −0,17 | ya |
| Random Forest | 98,9 | 98,9 | 98,05 | 98,05 | **98,33** | −0,57 | ya |
| Ridge | 50,1 | 50,9 | 97,46 | 97,46 | **97,38** | +47,28 | ya |
| SVM (linear) | 14,5 | 3,7 | 96,09 | 96,09 | **95,95** | +81,45 | ya |
| Decision Tree | 93,3 | 93,2 | 92,98 | 92,98 | **93,93** | +0,63 | ya |
| Naive Bayes | 24,0 | 16,2 | 86,35 | 86,35 | **86,07** | +62,07 | ya |
| AdaBoost | 39,4 | 30,9 | 39,75 | 39,75 | **41,19** | +1,79 | ya |
| Dummy | 14,6 | 3,7 | 14,29 | 14,29 | **14,29** | −0,31 | ya |

## 4. Catatan

1. Paper tidak menyebut apakah Tabel 2–3 berisi skor CV atau test. Tabel 6 paper menyebut 99,4% sebagai *test
   accuracy*, sehingga replikasi dibandingkan pada keduanya.
2. **Tabel 2**: replikasi lebih tinggi dari paper untuk hampir semua model (Extra Trees +4,0 poin). Paper tidak cukup
   rinci untuk memastikan penyebabnya; kemungkinan perbedaan normalisasi, ruang grid, atau prosedur PyCaret.
3. **Tabel 3**: model kuat (Extra Trees, LightGBM, Random Forest, QDA, Gradient Boosting, LDA) setara dengan paper
   (selisih < 1 poin). Di paper, Logistic Regression, SVM, KNN, Naive Bayes, dan Ridge jatuh ke 14–50%. Di replikasi
   model-model itu tetap 86–99% karena input distandardisasi di setiap pipeline.
4. **Beda R1 vs R2** hanya ada pada fitur awal:
   - **QDA**: CV 94,72% → 93,12%. Fiturnya sangat kolinear sehingga QDA sensitif terhadap perbedaan aritmetika
     floating-point antara Linux (Kaggle) dan Windows (lokal).
   - **LightGBM**: CV 99,29% → 99,27%, test sama.

   Semua baris lain identik sampai 2 desimal.
5. Rincian deviasi (library, hardware, preprocessing) ada di Bagian 15 `01_replikasi.ipynb`; log per run ada di
   [`log_eksperimen.md`](log_eksperimen.md).
