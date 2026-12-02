"""Unduh TESS (rilis resmi, Borealis doi:10.5683/SP2/E8H2MF, lisensi CC BY-NC 4.0) ke 14 folder emosi.

Setiap file diverifikasi dengan MD5 dari metadata Borealis. File yang sudah ada dan MD5-nya cocok dilewati, jadi skrip
ini juga bisa dipakai untuk memeriksa keutuhan data yang sudah diunduh.

Pemakaian:
    python scripts/download_tess.py              # ke data/TESS
    python scripts/download_tess.py --out D:/data/TESS
"""
import argparse
import hashlib
import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

META_URL = "https://borealisdata.ca/api/datasets/:persistentId/?persistentId=doi:10.5683/SP2/E8H2MF"
FILE_URL = "https://borealisdata.ca/api/access/datafile/%d"
FOLDER = {  # (penutur, sufiks emosi di nama file) -> nama folder kanonik yang dipakai notebook
    ("OAF", "angry"): "OAF_angry", ("OAF", "disgust"): "OAF_disgust", ("OAF", "fear"): "OAF_Fear",
    ("OAF", "happy"): "OAF_happy", ("OAF", "neutral"): "OAF_neutral", ("OAF", "ps"): "OAF_Pleasant_surprise",
    ("OAF", "sad"): "OAF_Sad",
    ("YAF", "angry"): "YAF_angry", ("YAF", "disgust"): "YAF_disgust", ("YAF", "fear"): "YAF_fear",
    ("YAF", "happy"): "YAF_happy", ("YAF", "neutral"): "YAF_neutral", ("YAF", "ps"): "YAF_pleasant_surprised",
    ("YAF", "sad"): "YAF_sad",
}
HEADERS = {"User-Agent": "tess-download-script"}


def target(out_dir, name):
    speaker = "OAF" if name.startswith("OA_") else name[:3]   # typo rilis resmi: OA_bite_neutral.wav milik OAF
    emotion = name.rsplit("_", 1)[1].rsplit(".", 1)[0]
    return os.path.join(out_dir, FOLDER[(speaker, emotion)], name)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(df, out_dir):
    path = target(out_dir, df["filename"])
    if os.path.exists(path) and md5(path) == df["md5"]:
        return "sudah ada"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    err = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(FILE_URL % df["id"], headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60) as r, open(path + ".part", "wb") as f:
                f.write(r.read())
            if md5(path + ".part") != df["md5"]:
                raise IOError("MD5 tidak cocok")
            os.replace(path + ".part", path)
            return "diunduh"
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("%s gagal: %s" % (df["filename"], err))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join("data", "TESS"), help="folder tujuan (default: data/TESS)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    with urllib.request.urlopen(urllib.request.Request(META_URL, headers=HEADERS), timeout=60) as r:
        files = [f["dataFile"] for f in json.load(r)["data"]["latestVersion"]["files"]]
    print("metadata Borealis: %d file" % len(files), flush=True)
    t0, count = time.time(), {"diunduh": 0, "sudah ada": 0}
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for i, fut in enumerate(as_completed([ex.submit(fetch, df, args.out) for df in files]), 1):
            count[fut.result()] += 1
            if i % 400 == 0:
                print("%d/%d file (%.0f s)" % (i, len(files), time.time() - t0), flush=True)
    folders = {d: len(os.listdir(os.path.join(args.out, d))) for d in sorted(os.listdir(args.out))}
    print("selesai: %s | %.0f s" % (count, time.time() - t0))
    print("file per folder:", folders)
    assert len(folders) == 14 and all(n == 200 for n in folders.values()), "struktur folder tidak lengkap"


if __name__ == "__main__":
    main()
