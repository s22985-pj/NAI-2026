# Zadanie 4 — drzewo decyzyjne i SVM

Autorzy: **Jakub Kleemann, Piotr Treder**. Python, jeden skrypt konsolowy.

## Dane i cel klasyfikacji

- [Abalone — UCI](https://archive.ics.uci.edu/dataset/1/abalone): 4177 rekordów.
  Klasyfikujemy **F (samica), M (samiec), I (osobnik młody)** na podstawie
  siedmiu pomiarów muszli i masy. W oryginalnym zadaniu UCI celem są pierścienie;
  tutaj świadomie zmieniamy zadanie na klasyfikację kolumny `Sex`.
  `Sex` nie jest wejściem modelu, a kolumnę `Rings` pomijamy.
- [Raisin — UCI](https://archive.ics.uci.edu/dataset/850/raisin): 900 rekordów,
  siedem cech kształtu, dwie klasy rodzynek: **Besni i Kecimen** (po 450).

**W tabeli zgłoszeń należy zmienić Iris na Abalone**, ponieważ polecenie
wyklucza Iris. Drugi zbiór pozostaje Raisin.

Dane są w `data/*.csv`; każdy plik ma siedem kolumn cech i ostatnią kolumnę
`Class`. CSV Abalone powstał z `abalone.data` przez przeniesienie `Sex` na koniec
i usunięcie `Rings`. CSV Raisin pochodzi z ARFF, bez zmian wartości i kolejności.
Oryginalne archiwa UCI są w tym samym katalogu. Nie trzeba pobierać danych
podczas uruchamiania programu.

Autorzy danych: Nash, Sellers, Talbot, Cawthorn i Ford (Abalone, 1994,
DOI: [10.24432/C55C7W](https://doi.org/10.24432/C55C7W)); Çinar, Koklu i Tasdemir
(Raisin, 2020, DOI: [10.24432/C5660T](https://doi.org/10.24432/C5660T)).
Oba zbiory: licencja CC BY 4.0, zgodnie ze stronami UCI.

## Uruchomienie

Sprawdzone na **Pythonie 3.10**. Użyj jawnie `py -3.10`, ponieważ samo
`py -3` może wskazywać inną wersję zainstalowanego Pythona.
Z katalogu repozytorium, PowerShell:

```powershell
cd "zad 4"
py -3.10 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Jeśli pojawi się błąd NumPy `_multiarray_umath`, sprawdź wersję:
`.venv\Scripts\python.exe --version`. To środowisko i zainstalowane pakiety
muszą używać tej samej wersji Pythona. Dla tej konfiguracji ponów powyższe
polecenia z `py -3.10`. W edytorze wybierz interpreter `zad 4/.venv/Scripts/python.exe`.

Wyniki wypisywane są w konsoli, wykresy zapisywane w `wyniki/`.
Aby dodatkowo otworzyć zwykłe okna wykresów Matplotlib:

```powershell
.venv\Scripts\python.exe main.py --pokaz
```

Aby zapisać również tekst konsoli:

```powershell
.venv\Scripts\python.exe main.py | Tee-Object -FilePath wyniki/wyniki.txt
```

## Co robi kod

1. `wczytaj` odczytuje cechy i klasy z CSV.
2. `przygotuj_modele` tworzy cztery drzewa i siedem wariantów SVM.
3. `eksperyment` dzieli dane, uczy modele, oblicza metryki i zapisuje wykresy.
4. `main` uruchamia eksperyment dla obu zbiorów.

Podział: **75% trening, 25% test**, z zachowaniem proporcji klas
(`stratify=y`) i stałym `random_state=42`.
SVM używa `StandardScaler`, który uczy się tylko na treningu.
Wszystkie modele otrzymują ten sam podział danego zbioru.

Metryki: accuracy, precision, recall i F1; trzy ostatnie w tabeli są
uśrednione **macro** (każda klasa ma taką samą wagę).
Dla dwóch z góry ustalonych modeli są także raporty klas i macierze pomyłek.
Przykłady wywołania `predict` wykorzystują pierwsze trzy rekordy testowe,
wypisują wszystkie cechy, prawdziwą klasę oraz predykcję drzewa i SVM.
Wykres rozrzutu pokazuje dwie cechy, ale klasyfikatory korzystają ze wszystkich siedmiu.

## Krótkie podsumowanie wyników

Accuracy na zbiorze testowym; pełne metryki: [wyniki.txt](wyniki/wyniki.txt).

| Model / parametry | Abalone | Raisin |
|---|---:|---:|
| Drzewo Gini, głębokość 3 | 0,524 | 0,867 |
| Drzewo Gini, głębokość 6 | 0,539 | 0,818 |
| Drzewo entropia, głębokość 3 | 0,519 | 0,871 |
| Drzewo entropia, głębokość 6 | 0,539 | 0,840 |
| SVM linear, C=0,1 | 0,534 | 0,862 |
| SVM linear, C=10 | 0,534 | 0,884 |
| SVM RBF, C=1, gamma=0,1 | 0,547 | 0,867 |
| SVM RBF, C=10, gamma=0,1 | 0,544 | 0,867 |
| SVM RBF, C=1, gamma=1 | 0,562 | 0,862 |
| SVM poly, C=1, degree=2 | 0,440 | 0,644 |
| SVM poly, C=1, degree=3 | 0,516 | 0,831 |

- **Głębokość drzewa:** na Raisin zwiększenie 3 → 6 poprawia wynik treningowy,
  ale pogarsza testowy — oznaka przeuczenia. Większe drzewo nie zawsze jest lepsze.
- **Gini a entropia:** różnice są niewielkie; zależą od danych i głębokości.
- **C:** większe C mocniej karze błędy treningowe. Dla liniowego SVM poprawiło
  wynik Raisin, ale nie Abalone. Dla RBF zwiększenie C nie poprawiło wyniku testowego.
- **Gamma:** określa zasięg wpływu próbki w RBF. Zmiana 0,1 → 1 poprawiła
  Abalone, a nieznacznie pogorszyła Raisin przy niezmienionym C=1.
- **Degree:** stopień 3 kernela wielomianowego był tu lepszy niż stopień 2.
  Dla `poly` pozostawiono domyślne `gamma='scale'` i `coef0=0`.
- Abalone jest trudniejsze: w raportach szczególnie słabo rozpoznawana jest klasa F.
  Nie ukrywamy błędnych predykcji w przykładach.

To porównanie na jednym podziale, nie dowód, że dany kernel zawsze wygrywa.
Nie dobieramy i nie ogłaszamy „najlepszego modelu” na podstawie testu;
do przykładów i macierzy z góry ustalono Gini depth=6 oraz RBF C=1 gamma=0,1.

## Wizualizacje i zrzuty wywołań

- Dane: [Abalone](wyniki/abalone_dane.png), [Raisin](wyniki/raisin_dane.png).
- Macierze i przykładowe predykcje:
  [Abalone](wyniki/abalone_klasyfikacja.png), [Raisin](wyniki/raisin_klasyfikacja.png).
- Rzeczywiste zrzuty okien wyników: poniżej.

![Wywołanie klasyfikatorów — Abalone](wyniki/zrzut_abalone.png)

![Wywołanie klasyfikatorów — Raisin](wyniki/zrzut_raisin.png)

## Materiały z polecenia

- [Entropy-Based Decision Trees — Ulqinaku i Ktona](https://jns.edu.al/wp-content/uploads/2024/01/M.UlqinakuA.Ktona-FINAL.pdf):
  entropia mierzy niejednorodność klas; podział drzewa ma ją zmniejszać.
- [Analysis of Depth of Entropy and GINI Index Based Decision Trees for Predicting Diabetes](https://www.researchgate.net/publication/357777690_Analysis_of_Depth_of_Entropy_and_GINI_Index_Based_Decision_Trees_for_Predicting_Diabetes):
  badano wpływ głębokości i kryterium drzewa. Wyniku dla cukrzycy nie przenosimy
  wprost na inne dane; dlatego porównujemy własne konfiguracje.
- [Zestawienie przykładowych zbiorów](https://machinelearningmastery.com/standard-machine-learning-datasets/).
- [Dokumentacja SVM i kerneli](https://scikit-learn.org/stable/modules/svm.html).

`DecisionTreeClassifier` jest drzewem typu CART; ustawienie `criterion='entropy'`
zmienia miarę podziału, nie zamienia implementacji w pełny algorytm ID3.
