import os
import re
import json
import pypdf

def extract_transactions(cale_pdf):
    """
	Takes the pdf and reads each line from it. It returns a list of
    transactions in which each transaction is a dictionary that has info
    about the date, the details and the sum of the respective transaction.
    """
    transactions = []

    regex_date = re.compile(r'^(\d{2})\s+[a-z]{3,12}\s+\d{4}')
    regex_sum = re.compile(r'\b\d{1,3}(?:,\d{3})*\.\d{2}(?!\.\d)\b')

    noise_words = ["UniCredit Bank", "unicredit.ro", "page",
                      "Extras", "Bancă", "Capital", "Operator",
                      "Bulevardul", "Sector", "Tel:", "Nume,",
                      "Petruț", "Șef", "Administrare", "DATA",
                      "Electronic", "Alexandra", "Fondurile",
                      "de Garantare", "TRANZACȚII", "PERIOADA",
                      "DENUMIRE", "ADRESA", "SUCURSALA",
                      "TIP CONT", "IBAN", "MONEDA", "EXTRAS",
                      "SUMAR", "Tranzacții", "RON", "Sume", "Sold"]

    # A transaction block contains all the text from one date to the next one
    transactions_blocks = []
    current_block = ""
    ignore_next_line = False

    try:
        with open(cale_pdf, "rb") as f:
            reader = pypdf.PdfReader(f)

            for page in reader.pages:
                plain_text = page.extract_text()
                if not plain_text:
                    continue

                if current_block:
                    transactions_blocks.append(current_block)
                    current_block = ""

                lines = plain_text.split("\n")
                ignore_next_line = False

                for line in lines:
                    line = line.strip()

                    if ignore_next_line:
                        ignore_next_line = False
                        continue

                    # The lines that contain info that has nothing to do with the
                    # transactions are ignored
                    if any(word in line for word in noise_words) or not line:
                        if any(x in line for x in ["Sold inițial", "Sold final", "Sume debitate", "Sume creditate", "Sold initial"]):
                            ignore_next_line = True
                        continue

                    if re.search(r'\d{2}\.\d{2}\.\d{4}', line):
                        continue

                    match_date = regex_date.match(line)
                    if match_date:
                        if current_block:
                            transactions_blocks.append(current_block)
                        current_block = line
                    else:
                        if current_block:
                            current_block += " " + line

            if current_block:
                transactions_blocks.append(current_block)

    except Exception as e:
        print(f"Eroare la citirea PDF-ului {cale_pdf}: {e}")
        return []

    for idx, block in enumerate(transactions_blocks):
        match_date = regex_date.match(block)
        if not match_date:
            continue

        day = int(match_date.group(1))
        sums_found = regex_sum.findall(block)

        if sums_found:
            formatted_sum = sums_found[-1]
            sum = formatted_sum.replace(',', '')
            clean_text = regex_date.sub('', block)
            clean_text = re.sub(rf'\s*{re.escape(formatted_sum)}\s*$', '', clean_text).strip()
            description = re.sub(r'\s+', ' ', clean_text)[:250]
        else:
            sum = "0.00"
            description = regex_date.sub('', block).strip()[:250]

        is_credit = True
        if any(word in description.upper() for word in ["COM", "PLATA", "CUMPARARE"]):
            is_credit = False

        # Added ID field for JSON formatting
        transactions.append({
            "transaction_id": idx + 1,
            "data": day,
            "description": description,
            "sum": sum,
            "is_credit": is_credit
        })

    return transactions

def process_pdf_directory(source_directory, output_directory):
    """
    Reads all the PDFs from the directory provided. It generates JSON objects,
    structures and saves them.
    """
    if not os.path.exists(output_directory):
        os.makedirs(output_directory)

    if not os.path.exists(source_directory):
        print(f"Eroare: Folderul {source_directory} nu există.")
        return

    files = os.listdir(source_directory)
    pdfs = [f for f in files if f.lower().endswith('.pdf')]

    print(f"Am găsit {len(pdfs)} fișiere PDF în {source_directory}...")

    for pdf_name in pdfs:
        pdf_path = os.path.join(source_directory, pdf_name)
        extracted_transactions = extract_transactions(pdf_path)

        json_obj = {
            "pdf_name": pdf_name,
            "numar_total_transactions": len(extracted_transactions),
            "transactions": extracted_transactions
        }

        json_name = os.path.splitext(pdf_name)[0] + ".json"
        output_json_path = os.path.join(output_directory, json_name)

        with open(output_json_path, "w", encoding="utf-8") as f_json:
            json.dump(json_obj, f_json, indent=4, ensure_ascii=False)

        print(f"Generat JSON succes: {json_name}")

# At runtime the program processes the whole test_data directory and places
# the output files in the
if __name__ == "__main__":
    process_pdf_directory("../test_data", "../output_json")