import re
import pypdf

def extrage_tranzactii_unicredit(cale_pdf):
    tranzactii = []

    # Expresie regulată (Regex) pentru a recunoaște începutul unui rând de tranzacție
    # Caută un tipar de genul: una sau două cifre (ziua), urmate de 3 litere (luna), urmate de 4 cifre (anul)
    # Ex: "12 IUL 2026" sau "05 AUG 2026"
    regex_data = re.compile(r'^(\d{2})\s+[a-z]{3}\s+\d{4}')

	# Caută cifre care pot avea virgulă ca separator de mii, urmate obligatoriu de punct și exact 2 zecimale.
	# Acceptă formate ca: "0.51", "1,250.00", "999,999.99" sau chiar mai mari.
    regex_suma = re.compile(r'\b\d{1,3}(?:,\d{3})*\.\d{2}\b')

    # Definirea listei de cuvinte de zgomot (o pui la începutul scriptului sau funcției)
    cuvinte_zgomot = ["UniCredit Bank", "unicredit.ro", "Pagina",
                      "Extras", "Bancă", "Capital", "Operator",
                      "Bulevardul", "Sector", "Tel:", "Nume,",
                      "Petruț", "Șef", "Administrare", "DATA",
                      "Electronic", "Alexandra", "Fondurile",
                      "de Garantare", "TRANZACȚII", "PERIOADA",
                      "DENUMIRE", "ADRESA", "SUCURSALA",
                      "TIP CONT", "IBAN", "MONEDA", "EXTRAS",
                      "SUMAR", "Tranzacții", "RON", "Sume", "Sold"]

    blocuri_tranzactii = []
    bloc_curent = ""

    ignora_linia_urmatoare = False

    try:
        with open(cale_pdf, "rb") as f:
            cititor = pypdf.PdfReader(f)

            for index_pagina, pagina in enumerate(cititor.pages):
                text_brut = pagina.extract_text()
                if not text_brut:
                    continue

                if bloc_curent:
                    blocuri_tranzactii.append(bloc_curent)
                    bloc_curent = ""

                linii = text_brut.split("\n")
                ignora_linia_urmatoare = False

                for linie in linii:
                    linie = linie.strip()

                    if ignora_linia_urmatoare:
                        ignora_linia_urmatoare = False
                        continue

                    # Ignorăm zgomotul evident (antet/subsol)
                    if any(cuvant in linie for cuvant in cuvinte_zgomot) or not linie:
                        if "Sold inițial" in linie or "Sold final" in linie or "Sume debitate" in linie or "Sume creditate" in linie:
                            ignora_linia_urmatoare = True
                        continue

                    # Verificăm dacă linia curentă începe cu o dată. Dacă nu, o ignorăm (sărim peste antet/subsol).
                    potrivire_data = regex_data.match(linie)
                    if potrivire_data:
                        if bloc_curent:
                            blocuri_tranzactii.append(bloc_curent)
                        bloc_curent = linie # Începem un bloc nou cu linia datei
                    else:
                        if bloc_curent:
                            bloc_curent += " " + linie

            if bloc_curent:
                blocuri_tranzactii.append(bloc_curent)

    except Exception as e:
        print(f"Eroare la citirea PDF-ului: {e}")
        return []

    for bloc in blocuri_tranzactii:
        potrivire_data = regex_data.match(bloc)
        if not potrivire_data:
            continue

        ziua = int(potrivire_data.group(1))

        # Extragem toate sumele din acest bloc concentrat
        sume_gasite = regex_suma.findall(bloc)

        if sume_gasite:
            suma = sume_gasite[-1]  # Suma tranzacției este garantat ultima din bloc

            # Curățăm blocul eliminând data de la început și suma de la sfârșit
            text_curat = regex_data.sub('', bloc)  # Scoatem data
            # Folosim un regex basic ca să eliminăm doar ultima apariție a sumei
            text_curat = re.sub(rf'\s*{re.escape(suma)}\s*$', '', text_curat).strip()

            descriere = re.sub(r'\s+', ' ', text_curat)[:250]  # Formatare fină
        else:
            suma = "0.00"
            descriere = regex_data.sub('', bloc).strip()[:250]

        # Stabilim tipul tranzacției pe baza cuvintelor cheie din descriere
        este_incasare = True
        if any(cuvant in descriere.upper() for cuvant in ["COM", "PLATA", "CUMPARARE"]):
            este_incasare = False

        tranzactii.append({
            "ziua": ziua,
            "descriere": descriere,
            "suma": suma,
            "este_incasare": este_incasare
        })

    return tranzactii

# --- TESTARE LOCALĂ ---
# Rulează asta pe laptopul tău cu un extras de test numit 'extras.pdf'
rezultate = extrage_tranzactii_unicredit("../test_data/Mai_2026.pdf")

print("--- TRANZACȚII EXTRASE ---")
for t in rezultate:
    tip = "Credit" if t["este_incasare"] else "Debit"
    print(f"Ziua: {t['ziua']} | Descriere: {t['descriere']} | Suma: {t['suma']} ({tip})")