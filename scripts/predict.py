"""Prediksi emosi dari file audio dengan model terbaik (wav2vec 2.0 + Logistic Regression).

Model dibuat oleh 03_hasil_analisis.ipynb (Bagian 12) dan disimpan di folder models/.

Contoh:
    python scripts/predict.py rekaman.wav
    python scripts/predict.py "data/penutur_baru/*.wav" --speaker-norm --output hasil.csv

--speaker-norm memakai model P3+SN: embedding dinormalisasi (z-score) dengan statistik semua file yang diberikan,
sehingga semua file harus berasal dari SATU penutur dan jumlahnya minimal 10. Rekaman itu juga harus berisi
CAMPURAN emosi (seperti saat training: statistik dihitung dari 7 emosi yang seimbang). Bila semua rekaman berisi emosi
yang sama, rata-rata penutur = ciri emosi itu sendiri, sehingga normalisasi menghapusnya dan prediksi menjadi acak.
Tanpa flag ini dipakai model P3.
"""
import argparse
import glob
import os
import sys
import warnings

os.environ.setdefault("NUMBA_DISABLE_INTEL_SVML", "1")   # lihat log_eksperimen.md, masalah teknis no. 7
warnings.filterwarnings("ignore")

import joblib  # noqa: E402
import librosa  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2Model  # noqa: E402
from transformers import logging as hf_logging  # noqa: E402

MODEL_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "models"))
MIN_SN_FILES = 10


def embed(paths, model_name, layer, sr):
    """Audio -> 16 kHz mono -> wav2vec 2.0 beku -> rata-rata waktu hidden_states[layer] (sama dengan cache Minggu 2)."""
    hf_logging.set_verbosity_error()
    fe = Wav2Vec2FeatureExtractor.from_pretrained(model_name)
    net = Wav2Vec2Model.from_pretrained(model_name).eval()
    out = []
    for p in paths:
        y, _ = librosa.load(p, sr=sr, mono=True)
        inputs = fe(y, sampling_rate=sr, return_tensors="pt")
        with torch.inference_mode():
            hidden = net(**inputs, output_hidden_states=True).hidden_states[layer]
        out.append(hidden[0].mean(0).numpy())
    return np.vstack(out)


def speaker_zscore(E):
    """z-score setiap dimensi dengan statistik semua rekaman penutur ini (tanpa label)."""
    mu, sd = E.mean(axis=0), E.std(axis=0)
    return (E - mu) / np.where(sd > 0, sd, 1.0)


def main():
    ap = argparse.ArgumentParser(description="Prediksi emosi (7 kelas TESS) dari file .wav.")
    ap.add_argument("audio", nargs="+", help="file .wav atau pola glob, mis. \"folder/*.wav\"")
    ap.add_argument("--speaker-norm", action="store_true",
                    help="pakai model P3+SN; semua file harus dari satu penutur, minimal %d file" % MIN_SN_FILES)
    ap.add_argument("--model-dir", default=MODEL_DIR, help="folder artefak model (default: models/)")
    ap.add_argument("--output", help="simpan hasil ke file CSV")
    args = ap.parse_args()

    paths = sorted({p for a in args.audio for p in (glob.glob(a) or [a])})
    missing = [p for p in paths if not os.path.isfile(p)]
    if missing:
        sys.exit("File tidak ditemukan: %s" % ", ".join(missing[:5]))
    if args.speaker_norm and len(paths) < MIN_SN_FILES:
        sys.exit("--speaker-norm butuh minimal %d rekaman dari penutur yang sama (diberikan: %d)." % (MIN_SN_FILES,
                                                                                                    len(paths)))

    name = "p3sn_wav2vec2_lr" if args.speaker_norm else "p3_wav2vec2_lr"
    bundle = joblib.load(os.path.join(args.model_dir, name + ".joblib"))
    E = embed(paths, bundle["w2v_model"], bundle["layer"], bundle["sampling_rate"])
    if bundle["speaker_norm"]:
        E = speaker_zscore(E)
    proba = bundle["model"].predict_proba(E)
    labels = list(bundle["model"].classes_)

    result = pd.DataFrame(proba, columns=labels)
    result.insert(0, "prediksi", np.array(labels)[proba.argmax(axis=1)])
    result.insert(0, "file", [os.path.basename(p) for p in paths])
    print("model: %s (layer %d, C = %s)" % (name, bundle["layer"], bundle["C"]))
    print(result.round(3).to_string(index=False))
    if args.output:
        result.to_csv(args.output, index=False)
        print("disimpan:", args.output)


if __name__ == "__main__":
    main()
