# LOL Enhancement

Projektni zadaci iz predmeta **POOS**: poboljšanje slika snimljenih pri slabom osvjetljenju (*low-light image enhancement*) na skupu podataka **LOL (LOw-Light)**.

Repozitorij sadrži kod za profiliranje i preprocesiranje skupa podataka te LaTeX dokumentaciju projekta.

## Sadržaj repozitorija

```
LOL Enhancement/
├── lol_dataset/              # skup podataka (NIJE u gitu, preuzima se sa Kaggle-a)
│   ├── our485/{low,high}/    #   485 parova za trening
│   └── eval15/{low,high}/    #   15 parova za test
├── lol_profiliranje.py       # Zadatak 3: profiliranje skupa podataka
├── POOS-Zadatak5_.ipynb      # Zadatak 5: preprocesiranje skupa podataka
├── output-Zadatak3/          # izlazi profiliranja (statistike, histogrami, primjeri)
├── output-Zadatak5/          # izlazi preprocesiranja (slike za dokumentaciju, split_*.csv)
├── POOS-dokumentacija/       # LaTeX dokumentacija
│   ├── POOS-dokumentacija.tex  # glavni fajl (preambula, naslovna, sadržaj)
│   ├── poglavlja/            # po jedan .tex fajl za svako poglavlje
│   └── media/                # slike koje dokumentacija uključuje
├── requirements.txt          # Python zavisnosti
└── README.md
```

## Preduslovi

- **Python 3.10+**
- **Jupyter** (VS Code sa ekstenzijom *Jupyter* ili JupyterLab) za pokretanje notebooka
- **XeLaTeX** (MiKTeX ili TeX Live) za kompajliranje dokumentacije
- Font **Times New Roman** (dolazi uz Windows i macOS; na Linuxu zamijenite npr. fontom *TeX Gyre Termes* u preambuli)

## 1. Priprema okruženja

Iz korijenskog foldera projekta:

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Ako PowerShell blokira aktivaciju, jednom pokrenite:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## 2. Skup podataka

Skup nije dio repozitorija zbog veličine. Preuzmite ga sa Kaggle-a:
<https://www.kaggle.com/datasets/soumikrakshit/lol-dataset>

Raspakujte ga tako da se u korijenu projekta dobije sljedeća struktura:

```
lol_dataset/
├── our485/
│   ├── low/    (485 slika)
│   └── high/   (485 slika)
└── eval15/
    ├── low/    (15 slika)
    └── high/   (15 slika)
```

Dodatni međufolderi (npr. `lol_dataset/lol_dataset/our485/...`) nisu problem, jer kod rekurzivno traži foldere `our485` i `eval15`.

## 3. Pokretanje koda

### Profiliranje skupa podataka (Zadatak 3)

U fajlu `lol_profiliranje.py` postavite putanju do skupa u varijabli `ROOT`
(preporučeno kao *raw* string, npr. `ROOT = r"C:\putanja\do\lol_dataset"`), a zatim:

```bash
python lol_profiliranje.py
```

Skripta ispisuje statistike u konzolu i snima `lol_statistika.csv`, `lol_sazetak.csv` te slike (`lol_histogrami.png`, `lol_kanali.png`, `lol_primjeri.png`, `lol_sum.png`) u folder iz kojeg je pokrenuta.

### Preprocesiranje skupa podataka (Zadatak 5)

1. Otvorite `POOS-Zadatak5_.ipynb` i odaberite kernel iz `.venv`.
2. U prvoj kodnoj ćeliji, ako se skup ne pronađe automatski, postavite
   `DATASET_PATH = Path(r"C:\putanja\do\lol_dataset")`.
3. Pokrenite *Run All* (*Restart & Run All*).

Notebook provjerava ispravnost parova, prikazuje čišćenje, transformacije, augmentaciju i podjelu skupa te snima:

- slike `prep_*.png` (koriste se u dokumentaciji),
- `prep_sazetak.csv`,
- `split_train.csv`, `split_val.csv`, `split_test.csv` (fiksna podjela, *seed* = 42).

Slike za dokumentaciju kopirajte u `POOS-dokumentacija/media/`.

## 4. Kompajliranje dokumentacije

Dokumentacija je podijeljena po poglavljima. Glavni fajl `POOS-dokumentacija.tex` uključuje poglavlja iz foldera `poglavlja/` pomoću `\input{...}`. Kompajlirajte iz foldera `POOS-dokumentacija/`:

```bash
cd POOS-dokumentacija
latexmk -xelatex POOS-dokumentacija.tex
```

ili ručno (tri puta, radi sadržaja i referenci):

```bash
xelatex POOS-dokumentacija.tex
xelatex POOS-dokumentacija.tex
xelatex POOS-dokumentacija.tex
```

U VS Code-u se može koristiti ekstenzija *LaTeX Workshop* (alat `xelatex`).

### Dodavanje novog poglavlja

1. Napravite `POOS-dokumentacija/poglavlja/naziv.tex` (počinje sa `\chapter{...}\label{ch:...}`).
2. Dodajte `\input{poglavlja/naziv}` u `POOS-dokumentacija.tex`, prije `\end{document}`.
3. Za slike i tabele koristite `\label{...}` i `\ref{...}` umjesto ručno upisanih brojeva.

## Napomene

- Sve nasumične operacije (podjela skupa, odabir primjera, augmentacija) koriste *seed* 42, pa su rezultati ponovljivi.
- Dokumentacija se oslanja na slike i brojeve iz notebooka. Nakon izmjene notebooka ponovo ga pokrenite i osvježite slike u `media/`.
