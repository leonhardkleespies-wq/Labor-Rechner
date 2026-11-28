import streamlit as st
import math
import csv
import io
from datetime import datetime

def verduennung(c1, c2, v2):
  if c1 <= 0 or c2 <= 0 or v2 <= 0:
    return "FEHLER: Alle Werte müssen größer als 0 sein."
  v1 = (c2 * v2) / c1
  if v1 > v2:
    return "ACHTUNG: v1 größer als v2, prüfe die Eingaben!"
  return v1

def einwaage(konzentration, volumen_l, molmasse):
  if konzentration <= 0 or volumen_l <= 0 or molmasse <= 0:
    return "FEHLER: Alle Werte müssen größer als 0 sein."
  masse = konzentration * volumen_l * molmasse
  return masse

def puffer_ph(pks, konz_base, konz_saeure):
  if konz_base <= 0 or konz_saeure <= 0:
    return "FEHLER: Konzentrationen müssen größer als 0 sein."
  ph = pks + math.log10(konz_base / konz_saeure)
  return ph

def mastermix(komponenten, anzahl_proben, extra=1):
  if anzahl_proben <= 0:
    return "FEHLER: Anzahl Proben muss größer als 0 sein."
  gesamt = anzahl_proben + extra
  ergebnis = {}
  for name, menge in komponenten.items():
    ergebnis[name] = menge * gesamt
  return ergebnis

def verduennungsreihe(start_konz, faktor, zielvolumen, anzahl_stufen):
  if start_konz <= 0 or faktor <= 1 or zielvolumen <= 0 or anzahl_stufen <= 0:
    return "FEHLER: Prüfe die Eingaben (Faktor muss größer als 1 sein)."
  probe = zielvolumen / faktor
  loesungsmittel = zielvolumen - probe
  stufen = []
  konz = start_konz
  for i in range(1, anzahl_stufen + 1):
    konz = konz / faktor
    stufen.append({
      "Stufe": i,
      "Konzentration": konz,
      "Probe (µl)": probe,
      "Lösungsmittel (µl)": loesungsmittel
    })
  return stufen

def od_zu_zellzahl(od, faktor):
  if od < 0 or faktor <= 0:
    return "FEHLER: OD darf nicht negativ und Faktor muss größer als 0 sein."
  zellzahl = od * faktor
  return zellzahl

def masse_mol_molmasse(masse, mol, molmasse):
  if masse == 0 and mol > 0 and molmasse > 0:
    return "Masse (g)", mol * molmasse
  elif mol == 0 and masse > 0 and molmasse > 0:
    return "Stoffmenge (mol)", masse / molmasse
  elif molmasse == 0 and masse > 0 and mol > 0:
    return "Molmasse (g/mol)", masse / mol
  else:
    return "FEHLER", "Genau ein Feld auf 0 lassen (das gesuchte), die anderen zwei ausfüllen."

def sequenz_bereinigen(text):
  zeilen = [z for z in text.splitlines() if not z.strip().startswith(">")]
  seq = "".join(zeilen).upper()
  seq = "".join(b for b in seq if not b.isspace() and not b.isdigit())
  if seq == "":
    return "FEHLER: Bitte eine DNA-Sequenz eingeben."
  ungueltig = sorted(set(b for b in seq if b not in "ACGT"))
  if ungueltig:
    return "FEHLER: Ungültige Zeichen in der Sequenz: " + ", ".join(ungueltig) + " (erlaubt sind nur A, C, G, T)."
  return seq

def gc_gehalt(seq):
  anzahl = {b: seq.count(b) for b in "ACGT"}
  gc = (anzahl["G"] + anzahl["C"]) / len(seq) * 100
  return anzahl, gc

def revers_komplement(seq):
  paare = {"A": "T", "T": "A", "G": "C", "C": "G"}
  return "".join(paare[b] for b in reversed(seq))

def primer_tm(seq):
  at = seq.count("A") + seq.count("T")
  gc = seq.count("G") + seq.count("C")
  if len(seq) < 14:
    return "Wallace-Regel 2·(A+T) + 4·(G+C)", 2 * at + 4 * gc
  return "64,9 + 41·(G+C−16,4)/Länge", 64.9 + 41 * (gc - 16.4) / len(seq)

BASEN = "TCAG"
AMINOSAEUREN = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
CODONS = {
  a + b + c: AMINOSAEUREN[16 * i + 4 * j + k]
  for i, a in enumerate(BASEN)
  for j, b in enumerate(BASEN)
  for k, c in enumerate(BASEN)
}

def translation(seq):
  protein = ""
  for i in range(0, len(seq) - 2, 3):
    protein += CODONS[seq[i:i + 3]]
  return protein

MOLMASSEN = {
  "NaCl": 58.44,
  "Tris": 121.14,
  "Glucose": 180.16,
  "EDTA": 292.24,
  "Glycin": 75.07,
  "Saccharose": 342.30,
  "Eigener Wert": 0.0
}

def zahl_text(wert):
  if isinstance(wert, float):
    return f"{wert:.10g}".replace(".", ",")
  return str(wert)

def export_knopf(rechner, dateiname, eingaben, ergebnisse):
  puffer = io.StringIO()
  schreiber = csv.writer(puffer, delimiter=";")
  schreiber.writerow(["Rechner", rechner])
  schreiber.writerow(["Datum", datetime.now().strftime("%d.%m.%Y %H:%M")])
  schreiber.writerow([])
  schreiber.writerow(["Typ", "Größe", "Wert", "Einheit"])
  for typ, zeilen in (("Eingabe", eingaben), ("Ergebnis", ergebnisse)):
    for groesse, wert, einheit in zeilen:
      schreiber.writerow([typ, groesse, zahl_text(wert), einheit])
  st.download_button(
    "Ergebnis herunterladen (CSV)",
    data=puffer.getvalue().encode("utf-8-sig"),
    file_name="labor-rechner_" + dateiname + "_" + datetime.now().strftime("%Y-%m-%d") + ".csv",
    mime="text/csv",
    on_click="ignore"
  )


st.title("Labor-Rechner")

auswahl = st.selectbox(
  "Was willst du berechnen?",
  ["Verdünnung", "Einwaage", "Puffer-pH", "PCR-Mastermix", "Verdünnungsreihe", "OD → Zellzahl", "g ↔ mol", "DNA-Sequenz"]
)

if auswahl == "Verdünnung":
  st.header("Verdünnung (C1*V1 = C2*V2)")
  c1 = st.number_input("Stammkonzentration c1", value=1.0)
  c2 = st.number_input("Zielkonzentration c2", value=0.1)
  v2 = st.number_input("Zielvolumen v2", value=100.0)
  if st.button("Berechnen"):
    ergebnis = verduennung(c1, c2, v2)
    st.write("Ergebnis:", ergebnis)
    if not isinstance(ergebnis, str):
      export_knopf("Verdünnung", "verduennung",
        [("Stammkonzentration c1", c1, ""), ("Zielkonzentration c2", c2, ""), ("Zielvolumen v2", v2, "")],
        [("Volumen Stammlösung v1", ergebnis, "wie v2")])

elif auswahl == "Einwaage":
  st.header("Einwaage (Masse in Gramm)")
  substanz = st.selectbox("Substanz", list(MOLMASSEN.keys()))
  start_mm = MOLMASSEN[substanz]
  konz = st.number_input("Konzentration (mol/l)", value=0.1)
  vol = st.number_input("Volumen (Liter)", value=0.5)
  mm = st.number_input("Molmasse (g/mol)", value=start_mm)
  if st.button("Berechnen"):
    ergebnis = einwaage(konz, vol, mm)
    st.write("Ergebnis (g):", ergebnis)
    if not isinstance(ergebnis, str):
      export_knopf("Einwaage", "einwaage",
        [("Substanz", substanz, ""), ("Konzentration", konz, "mol/l"), ("Volumen", vol, "l"), ("Molmasse", mm, "g/mol")],
        [("Masse", ergebnis, "g")])


elif auswahl == "Puffer-pH":
  st.header("Puffer-pH (Henderson-Hasselbalch)")
  pks = st.number_input("pKs-Wert", value=4.76)
  base = st.number_input("Konzentration Base", value=0.1)
  saeure = st.number_input("Konzentration Säure", value=0.1)
  if st.button("Berechnen"):
    ph_wert = puffer_ph(pks, base, saeure)
    if isinstance(ph_wert, str):
      st.write(ph_wert)
    else:
      st.write("pH:", round(ph_wert, 2))
      export_knopf("Puffer-pH", "puffer-ph",
        [("pKs-Wert", pks, ""), ("Konzentration Base", base, ""), ("Konzentration Säure", saeure, "")],
        [("pH", round(ph_wert, 2), "")])

elif auswahl == "PCR-Mastermix":
  st.header("PCR-Mastermix")
  proben = st.number_input("Anzahl Proben", value=8, step=1)
  extra = st.number_input("Extra-Proben (Sicherheit)", value=1, step=1)
  komponenten = {
    "Puffer": 2.0,
    "dNTPs": 0.5,
    "Primer vorwärts": 1.0,
    "Primer rückwärts": 1.0,
    "Polymerase": 0.25,
    "Wasser": 15.25
  }
  if st.button("Berechnen"):
    ergebnis = mastermix(komponenten, int(proben), int(extra))
    if isinstance(ergebnis, dict):
      st.subheader("Mastermix-Mengen (µl):")
      for name, menge in ergebnis.items():
        st.write(name, ":", round(menge, 2), "µl")
      export_knopf("PCR-Mastermix", "mastermix",
        [("Anzahl Proben", int(proben), ""), ("Extra-Proben", int(extra), "")]
          + [(name + " pro Probe", menge, "µl") for name, menge in komponenten.items()],
        [(name + " gesamt", round(menge, 2), "µl") for name, menge in ergebnis.items()])
    else:
      st.write(ergebnis)

elif auswahl == "Verdünnungsreihe":
  st.header("Serielle Verdünnungsreihe")
  start = st.number_input("Startkonzentration", value=1.0)
  faktor = st.number_input("Verdünnungsfaktor (z.B. 10 für 1:10)", value=10.0)
  zielvol = st.number_input("Zielvolumen pro Röhrchen (µl)", value=1000.0)
  stufen_zahl = st.number_input("Anzahl Stufen", value=3, step=1)
  if st.button("Berechnen"):
    ergebnis = verduennungsreihe(start, faktor, zielvol, int(stufen_zahl))
    if isinstance(ergebnis, list):
      for stufe in ergebnis:
        st.write(
          "Stufe", stufe["Stufe"],
          "→ Konz.", round(stufe["Konzentration"], 5),
          "| Probe:", round(stufe["Probe (µl)"], 1), "µl",
          "| Lösungsmittel:", round(stufe["Lösungsmittel (µl)"], 1), "µl"
        )
      zeilen = []
      for stufe in ergebnis:
        nr = "Stufe " + str(stufe["Stufe"]) + " "
        zeilen += [
          (nr + "Konzentration", stufe["Konzentration"], ""),
          (nr + "Probe", round(stufe["Probe (µl)"], 1), "µl"),
          (nr + "Lösungsmittel", round(stufe["Lösungsmittel (µl)"], 1), "µl")
        ]
      export_knopf("Verdünnungsreihe", "verduennungsreihe",
        [("Startkonzentration", start, ""), ("Verdünnungsfaktor", faktor, ""),
         ("Zielvolumen pro Röhrchen", zielvol, "µl"), ("Anzahl Stufen", int(stufen_zahl), "")],
        zeilen)
    else:
      st.write(ergebnis)
elif auswahl == "OD → Zellzahl":
  st.header("OD₆₀₀ → Zellzahl")
  faktoren = {
    "E. coli": 800000000.0,
    "Hefe (S. cerevisiae)": 30000000.0,
    "Eigener Wert": 1.0
  }
  organismus = st.selectbox("Organismus", list(faktoren.keys()))
  start_faktor = faktoren[organismus]
  od = st.number_input("OD₆₀₀", value=1.0)
  faktor = st.number_input("Umrechnungsfaktor (Zellen/ml pro OD)", value=start_faktor)
  if st.button("Berechnen"):
    ergebnis = od_zu_zellzahl(od, faktor)
    if isinstance(ergebnis, str):
      st.write(ergebnis)
    else:
      st.write("Zellzahl:", ergebnis, "Zellen/ml")
      export_knopf("OD → Zellzahl", "od-zellzahl",
        [("Organismus", organismus, ""), ("OD600", od, ""), ("Umrechnungsfaktor", faktor, "Zellen/ml pro OD")],
        [("Zellzahl", ergebnis, "Zellen/ml")])

elif auswahl == "g ↔ mol":
  st.header("g ↔ mol Umrechner")
  st.write("Fülle zwei Felder aus, lass das gesuchte auf 0. Wähle „Eigener Wert“, wenn du die Molmasse berechnen willst.")
  substanz = st.selectbox("Substanz", list(MOLMASSEN.keys()))
  masse = st.number_input("Masse (g)", value=0.0)
  mol = st.number_input("Stoffmenge (mol)", value=0.0)
  molmasse = st.number_input("Molmasse (g/mol)", value=MOLMASSEN[substanz])
  if st.button("Berechnen"):
    name, wert = masse_mol_molmasse(masse, mol, molmasse)
    if name == "FEHLER":
      st.write(wert)
    else:
      st.write(name, ":", round(wert, 4))
      export_knopf("g ↔ mol", "g-mol",
        [("Substanz", substanz, ""), ("Masse", masse, "g"), ("Stoffmenge", mol, "mol"), ("Molmasse", molmasse, "g/mol")],
        [(name, round(wert, 4), "")])

elif auswahl == "DNA-Sequenz":
  st.header("DNA-Sequenzanalyse")
  eingabe = st.text_area("DNA-Sequenz (5'→3', FASTA-Kopfzeilen mit > werden ignoriert)", value="ATGGCTAGCTAGGCTTAA")
  if st.button("Analysieren"):
    seq = sequenz_bereinigen(eingabe)
    if seq.startswith("FEHLER"):
      st.write(seq)
    else:
      anzahl, gc = gc_gehalt(seq)
      st.subheader("Länge & GC-Gehalt")
      st.write("Länge:", len(seq), "bp")
      st.write("A:", anzahl["A"], "| T:", anzahl["T"], "| G:", anzahl["G"], "| C:", anzahl["C"])
      st.write("GC-Gehalt:", round(gc, 1), "%")

      st.subheader("Revers-Komplement (5'→3')")
      st.code(revers_komplement(seq), language=None)

      st.subheader("Primer-Tm")
      methode, tm = primer_tm(seq)
      st.write("Tm:", round(tm, 1), "°C  (", methode, ")")
      if len(seq) > 40:
        st.write("Hinweis: Die Tm-Formel ist nur für Primer (ca. 15–40 Basen) sinnvoll.")

      st.subheader("Translation → Protein (Leseraster 1)")
      protein = translation(seq)
      if protein == "":
        st.write("Sequenz zu kurz für ein Codon (mindestens 3 Basen).")
      else:
        st.code(protein, language=None)
        st.write("\\* = Stopcodon")
        if len(seq) % 3 != 0:
          st.write("Hinweis:", len(seq) % 3, "Base(n) am Ende bilden kein vollständiges Codon und wurden ignoriert.")

      export_knopf("DNA-Sequenz", "dna-sequenz",
        [("Sequenz (5'→3')", seq, "")],
        [("Länge", len(seq), "bp"),
         ("A", anzahl["A"], ""), ("T", anzahl["T"], ""), ("G", anzahl["G"], ""), ("C", anzahl["C"], ""),
         ("GC-Gehalt", round(gc, 1), "%"),
         ("Revers-Komplement (5'→3')", revers_komplement(seq), ""),
         ("Primer-Tm", round(tm, 1), "°C"),
         ("Tm-Methode", methode, ""),
         ("Protein (Leseraster 1)", protein, "")])
