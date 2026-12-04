# Profiliranje LOL (LOw-Light) dataseta

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = "C:\Radna površina\LOL Enhancement\lol_dataset"

def find_dir(root, split, kind):
    """Nađi folder tipa .../<split>/<kind> bez obzira na dodatne nivoe foldera."""
    for dp, dn, _ in os.walk(root):
        if os.path.basename(dp).lower() == kind and os.path.basename(os.path.dirname(dp)).lower() == split:
            return dp
    raise FileNotFoundError(f"Nije nađen {split}/{kind} u {root}")

SPLITS = {"train": "our485", "test": "eval15"}

# ---------- 2. Provjera uparenosti i dimenzija ----------
rows = []
for split, folder in SPLITS.items():
    low_dir = find_dir(ROOT, folder, "low")
    high_dir = find_dir(ROOT, folder, "high")
    low_files = sorted(os.listdir(low_dir))
    high_files = sorted(os.listdir(high_dir))
    print(f"[{split}] low: {len(low_files)}, high: {len(high_files)}, "
          f"isti nazivi: {low_files == high_files}")

    for f in low_files:
        for kind, d in (("low", low_dir), ("high", high_dir)):
            path = os.path.join(d, f)
            img = Image.open(path)
            arr = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
            h, w = arr.shape[:2]
            gray = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]

            # Procjena šuma: std visokofrekventnog ostatka u tamnim pikselima
            residual = gray - gaussian_filter(gray, sigma=2)
            dark = gray < 0.2
            noise = residual[dark].std() if dark.sum() > 100 else np.nan

            rows.append({
                "split": split, "kind": kind, "file": f, "path": path,
                "mode": img.mode, "h": h, "w": w,
                "mean_gray": gray.mean(), "std_gray": gray.std(),   # std ~ kontrast
                "mean_R": arr[..., 0].mean(), "mean_G": arr[..., 1].mean(), "mean_B": arr[..., 2].mean(),
                "dark_frac": dark.mean(),        # udio piksela sa svjetlinom < 0.2
                "noise_dark": noise,
            })

df = pd.DataFrame(rows)
df.to_csv("output-Zadatak3/lol_statistika.csv", index=False)

# ---------- 3. Dimenzije i format ----------
print("\nDimenzije (h, w) i modovi:")
print(df.groupby(["h", "w", "mode"]).size())

# ---------- 4. Opisne statistike ----------
cols = ["mean_gray", "std_gray", "mean_R", "mean_G", "mean_B", "dark_frac", "noise_dark"]
summary = df.groupby("kind")[cols].agg(["mean", "median", "min", "max"]).T
print("\nStatistika po vrsti slike (low vs high):")
print(summary.round(4))
summary.round(4).to_csv("output-Zadatak3/lol_sazetak.csv")

# Test vs trening posebno
print("\nSrednja svjetlina po splitu i vrsti:")
print(df.groupby(["split", "kind"])["mean_gray"].describe().round(4))

# Odnos svjetline high/low po paru
piv = df.pivot_table(index=["split", "file"], columns="kind", values="mean_gray")
piv["ratio"] = piv["high"] / piv["low"]
print("\nOdnos srednje svjetline high/low:")
print(piv["ratio"].describe().round(2))

# ---------- 5. Histogrami svjetline ----------
def hist_gray(paths, bins=64):
    h = np.zeros(bins)
    for p in paths:
        g = np.asarray(Image.open(p).convert("L"), dtype=np.float32) / 255.0
        h += np.histogram(g, bins=bins, range=(0, 1))[0]
    return h / h.sum()

bins = 64
x = np.linspace(0, 1, bins, endpoint=False) + 0.5 / bins
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
for kind, color in (("low", "tab:blue"), ("high", "tab:orange")):
    ax[0].plot(x, hist_gray(df[df.kind == kind].path, bins), label=kind, color=color)
ax[0].set_title("Histogram svjetline (cijeli skup)")
ax[0].set_xlabel("Svjetlina (0-1)"); ax[0].set_ylabel("Udio piksela"); ax[0].legend()

ax[1].hist(df[df.kind == "low"].mean_gray, bins=30, alpha=0.7, label="low")
ax[1].hist(df[df.kind == "high"].mean_gray, bins=30, alpha=0.7, label="high")
ax[1].set_title("Raspodjela srednje svjetline po slici")
ax[1].set_xlabel("Srednja svjetlina"); ax[1].set_ylabel("Broj slika"); ax[1].legend()
plt.tight_layout(); plt.savefig("output-Zadatak3/lol_histogrami.png", dpi=150); plt.show()

# ---------- 6. Srednje vrijednosti po RGB kanalima ----------
ch = df.groupby("kind")[["mean_R", "mean_G", "mean_B"]].mean()
ch.T.plot(kind="bar", figsize=(5, 4), title="Srednja vrijednost po kanalu")
plt.ylabel("Srednja vrijednost (0-1)"); plt.tight_layout()
plt.savefig("output-Zadatak3/lol_kanali.png", dpi=150); plt.show()

# ---------- 7. Primjeri parova (low | high) ----------
rng = np.random.default_rng(42)
sample = df[(df.split == "train") & (df.kind == "low")].sample(5, random_state=42)
fig, axes = plt.subplots(5, 2, figsize=(8, 12))
for i, (_, r) in enumerate(sample.iterrows()):
    low = Image.open(r.path)
    high = Image.open(r.path.replace(os.sep + "low" + os.sep, os.sep + "high" + os.sep))
    axes[i, 0].imshow(low); axes[i, 0].set_title(f"low ({r.file})", fontsize=9)
    axes[i, 1].imshow(high); axes[i, 1].set_title("high", fontsize=9)
    for a in axes[i]: a.axis("off")
plt.tight_layout(); plt.savefig("output-Zadatak3/lol_primjeri.png", dpi=150); plt.show()

# ---------- 8. Vizuelni prikaz šuma (crop tamnog dijela, pojačan) ----------
r = sample.iloc[0]
img = np.asarray(Image.open(r.path).convert("RGB"), dtype=np.float32) / 255.0
crop = img[150:250, 250:400]
fig, ax = plt.subplots(1, 2, figsize=(9, 4))
ax[0].imshow(crop); ax[0].set_title("Crop (original)")
ax[1].imshow(np.clip(crop * (0.6 / max(crop.mean(), 1e-3)), 0, 1)); ax[1].set_title("Crop (pojačana svjetlina)")
for a in ax: a.axis("off")
plt.tight_layout(); plt.savefig("output-Zadatak3/lol_sum.png", dpi=150); plt.show()