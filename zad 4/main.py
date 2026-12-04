"""Zadanie 4: klasyfikacja danych Abalone i Raisin drzewem decyzyjnym i SVM.

Autorzy: Jakub Kleemann, Piotr Treder.
Środowisko: Python 3.10+, pip install -r requirements.txt.
Uruchomienie: python main.py; python main.py --pokaz otwiera też wykresy.
Dane: https://archive.ics.uci.edu/dataset/1/abalone
      https://archive.ics.uci.edu/dataset/850/raisin
Abalone: rozpoznajemy F/M/I z 7 pomiarów, nie przewidujemy liczby pierścieni.
Raisin: rozpoznajemy odmianę Besni/Kecimen z 7 cech kształtu.
"""

import csv
from pathlib import Path
import sys

import matplotlib
matplotlib.use("TkAgg" if "--pokaz" in sys.argv else "Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (accuracy_score, classification_report,
                             ConfusionMatrixDisplay, precision_recall_fscore_support)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

FOLDER = Path(__file__).resolve().parent


def wczytaj(nazwa):
    """Wczytaj CSV. Zwróć macierz cech X, etykiety y i nazwy cech."""
    with (FOLDER / "data" / f"{nazwa}.csv").open(encoding="utf-8", newline="") as plik:
        wiersze = list(csv.reader(plik))
    cechy = wiersze[0][:-1]
    X = np.array([wiersz[:-1] for wiersz in wiersze[1:]], dtype=float)
    y = np.array([wiersz[-1] for wiersz in wiersze[1:]])
    return X, y, cechy


def przygotuj_modele():
    """Zwróć cztery drzewa i siedem konfiguracji SVM do porównania."""
    modele = {}
    for kryterium in ("gini", "entropy"):
        for glebokosc in (3, 6):
            nazwa = f"Drzewo {kryterium}, depth={glebokosc}"
            modele[nazwa] = DecisionTreeClassifier(
                criterion=kryterium, max_depth=glebokosc, random_state=42)
    ustawienia = [
        ("SVM linear C=0.1", {"kernel": "linear", "C": 0.1}),
        ("SVM linear C=10", {"kernel": "linear", "C": 10}),
        ("SVM rbf C=1 gamma=0.1", {"kernel": "rbf", "C": 1, "gamma": 0.1}),
        ("SVM rbf C=10 gamma=0.1", {"kernel": "rbf", "C": 10, "gamma": 0.1}),
        ("SVM rbf C=1 gamma=1", {"kernel": "rbf", "C": 1, "gamma": 1}),
        ("SVM poly C=1 degree=2", {"kernel": "poly", "C": 1, "degree": 2}),
        ("SVM poly C=1 degree=3", {"kernel": "poly", "C": 1, "degree": 3}),
    ]
    for nazwa, parametry in ustawienia:
        # Skaler uczy się tylko na treningu; predict skaluje test tak samo.
        modele[nazwa] = make_pipeline(StandardScaler(), SVC(**parametry))
    return modele


def eksperyment(nazwa):
    """Naucz modele jednego zbioru, wypisz metryki i predykcje, zapisz wykresy."""
    X, y, cechy = wczytaj(nazwa)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=42)
    klasy, liczebnosci = np.unique(y, return_counts=True)
    print(f"\n=== {nazwa.upper()} ===")
    print("Klasy:", dict(zip(klasy.tolist(), liczebnosci.tolist())))
    print(f"Trening: {len(X_train)}, test: {len(X_test)}, cechy: {len(cechy)}")
    print("Kolejność cech:", ", ".join(cechy))
    print(f"{'Model':32} {'Train':>7} {'Acc':>7} {'Prec':>7} {'Recall':>7} {'F1':>7}")
    modele = przygotuj_modele()
    metryki = {}
    for opis, model in modele.items():
        model.fit(X_train, y_train)
        predykcje = model.predict(X_test)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, predykcje, average="macro", zero_division=0)
        acc = accuracy_score(y_test, predykcje)
        train_acc = accuracy_score(y_train, model.predict(X_train))
        metryki[opis] = (train_acc, acc, precision, recall, f1)
        print(f"{opis:32} {train_acc:7.3f} {acc:7.3f} {precision:7.3f} {recall:7.3f} {f1:7.3f}")

    # Te dwa modele ustalamy z góry, zamiast wybierać je po wyniku testowym.
    wybrane = ("Drzewo gini, depth=6", "SVM rbf C=1 gamma=0.1")
    for opis in wybrane:
        print(f"\nRaport klas: {opis}")
        print(classification_report(y_test, modele[opis].predict(X_test), zero_division=0))
    print("Przykładowe wywołania predict — pierwsze 3 rekordy TESTOWE:")
    przyklady = []
    for i in range(3):
        probka = X_test[i:i + 1]
        drzewo = modele[wybrane[0]].predict(probka)[0]
        svm = modele[wybrane[1]].predict(probka)[0]
        print(f"X = {probka[0].tolist()}")
        tekst = f"Przykład {i + 1}: prawdziwa={y_test[i]}, drzewo={drzewo}, SVM={svm}"
        print(tekst)
        przyklady.append(tekst)

    fig, osie = plt.subplots(1, 2, figsize=(10, 4), num=f"{nazwa} - klasyfikacja")
    for os, opis in zip(osie, wybrane):
        ConfusionMatrixDisplay.from_predictions(
            y_test, modele[opis].predict(X_test), labels=klasy, ax=os, colorbar=False)
        os.set_title(f"{opis}\nAccuracy={metryki[opis][1]:.3f}, F1 macro={metryki[opis][4]:.3f}")
        os.set_xlabel("Przewidziana klasa")
        os.set_ylabel("Prawdziwa klasa")
    fig.suptitle(f"{nazwa.upper()} — wywołanie klasyfikatorów na danych testowych")
    fig.text(0.06, 0.02, "\n".join(przyklady), fontsize=9)
    fig.tight_layout(rect=(0, 0.16, 1, 0.94))
    fig.savefig(FOLDER / "wyniki" / f"{nazwa}_klasyfikacja.png", dpi=140)

    # Prosta wizualizacja danych: dwa pomiary, kolor oznacza klasę.
    fig, os = plt.subplots(figsize=(7, 4), num=f"{nazwa} - dane")
    for klasa in klasy:
        maska = y == klasa
        os.scatter(X[maska, 0], X[maska, 1], label=klasa, s=12, alpha=0.5)
    os.set(xlabel=cechy[0], ylabel=cechy[1], title=f"{nazwa.upper()} — dwie z siedmiu cech")
    os.legend()
    fig.tight_layout()
    fig.savefig(FOLDER / "wyniki" / f"{nazwa}_dane.png", dpi=140)


def main():
    """Uruchom oba zbiory; --pokaz dodatkowo wyświetla zwykłe okna wykresów."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    (FOLDER / "wyniki").mkdir(exist_ok=True)
    print("Wywołanie: python main.py")
    for nazwa in ("abalone", "raisin"):
        eksperyment(nazwa)
    print("\nZapisano wykresy w katalogu wyniki.")
    if "--pokaz" in sys.argv:
        plt.show()
    else:
        plt.close("all")


if __name__ == "__main__":
    main()
