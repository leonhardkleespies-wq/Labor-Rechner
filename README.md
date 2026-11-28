# Labor-Rechner

Eine kleine Web-App mit [Streamlit](https://streamlit.io) für typische Rechnungen im Biologie- und Chemielabor. Du wählst einen Rechner aus dem Menü, gibst deine Werte ein und klickst auf „Berechnen“.

## Rechner

| Rechner | Was er berechnet |
|---|---|
| **Verdünnung** | Benötigtes Volumen der Stammlösung nach C1·V1 = C2·V2 |
| **Einwaage** | Masse in Gramm aus Konzentration (mol/l), Volumen (l) und Molmasse. Molmassen für NaCl, Tris, Glucose, EDTA, Glycin und Saccharose sind hinterlegt, eigene Werte sind möglich. |
| **Puffer-pH** | pH-Wert eines Puffers nach Henderson-Hasselbalch |
| **PCR-Mastermix** | Mengen pro Komponente (Puffer, dNTPs, Primer, Polymerase, Wasser) für eine Anzahl Proben plus Sicherheitsreserve |
| **Verdünnungsreihe** | Konzentration, Proben- und Lösungsmittelvolumen für jede Stufe einer seriellen Verdünnung |
| **OD → Zellzahl** | Zellen/ml aus der OD₆₀₀, mit Umrechnungsfaktoren für E. coli und Hefe (S. cerevisiae) oder einem eigenen Faktor |
| **g ↔ mol** | Masse, Stoffmenge oder Molmasse: zwei Werte eingeben, der dritte (auf 0 gelassen) wird berechnet. Die Molmasse wird aus derselben Substanzliste wie bei der Einwaage vorbelegt. Mit „Eigener Wert“ bleibt sie auf 0, um sie berechnen zu lassen. |
| **DNA-Sequenz** | Länge, Basenzusammensetzung und GC-Gehalt, Revers-Komplement, Primer-Tm und Translation in die Proteinsequenz |

### Hinweise zur DNA-Sequenzanalyse

- Die Sequenz wird in 5'→3'-Richtung eingegeben. Groß- und Kleinschreibung, Leerzeichen, Zeilenumbrüche, Zahlen und FASTA-Kopfzeilen (beginnend mit `>`) werden ignoriert.
- Erlaubt sind nur A, C, G und T. Andere Zeichen (auch `N`) führen zu einer Fehlermeldung.
- **Primer-Tm:** Unter 14 Basen gilt die Wallace-Regel 2·(A+T) + 4·(G+C), ab 14 Basen die Formel 64,9 + 41·(G+C − 16,4)/Länge. Beides sind Näherungen für Primer, keine exakten Werte.
- **Translation:** Standard-Codetabelle, Leseraster 1. Stopcodons erscheinen als `*`, übrige Basen am Ende werden ignoriert.

## Ergebnisse exportieren

Nach jeder Berechnung erscheint unter dem Ergebnis der Knopf **„Ergebnis herunterladen (CSV)“**. Die Datei enthält:

- den Namen des Rechners sowie Datum und Uhrzeit,
- eine Tabelle mit den Spalten Typ, Größe, Wert und Einheit, in der alle Eingaben und alle Ergebnisse stehen.

Der Dateiname nennt Rechner und Datum, zum Beispiel `labor-rechner_verduennungsreihe_2026-11-29.csv`. Die Datei lässt sich direkt im deutschen Excel öffnen: Spalten sind mit Semikolon getrennt, Zahlen haben ein Dezimalkomma, Umlaute und µ werden richtig angezeigt. Bei einer Fehlermeldung gibt es keinen Download.

## Installation

Du brauchst [Python](https://www.python.org) 3 und Streamlit 1.43 oder neuer (wird automatisch installiert). Dann im Projektordner:

```
python -m pip install -r requirements.txt
```

## Starten

```
python -m streamlit run app.py
```

Die App öffnet sich danach im Browser unter http://localhost:8501. Beenden kannst du sie im Terminal mit `Strg+C`.

## Aufbau

Die ganze App steht in `app.py`: oben die Rechenfunktionen, darunter die Streamlit-Oberfläche mit einem Abschnitt pro Rechner.

Die Substanzliste mit den Molmassen steht in `MOLMASSEN` oben in `app.py`. Eine dort ergänzte Substanz erscheint automatisch in den Rechnern Einwaage und g ↔ mol.
