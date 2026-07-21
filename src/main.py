import sys
import os
import json
import time
import pyautogui
import keyboard

# Safety delay for older systems
pyautogui.PAUSE = 0.4

is_paused = False

def change_pause():
    global is_paused
    is_paused = not is_paused
    if is_paused:
        print("\n[PAUZĂ ACTIVATĂ] Robotul s-a oprit temporar.")
        print("Apasă din nou F12 când aplicația își revine pentru a continua...")
    else:
        print("\n[RELUARE] Robotul continuă introducerea tranzacțiilor...\n")

def run_RPA_from_json(json_path):
    """
    Reads structured JSON data and sends keyboard events to the accounting application.
    """
    if not os.path.exists(json_path):
        print(f"Eroare: Fișierul JSON specificat nu există: {json_path}")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        project_data = json.load(f)

    # Reading JSON using original keys
    pdf_name = project_data.get("nume_pdf", "Necunoscut")
    transactions = project_data.get("tranzactii", [])

    print(f"\n[RPA] S-au încărcat datele pentru extrasul: {pdf_name}")
    print(f"[RPA] Tranzacții totale găsite: {len(transactions)}")
    print("==================================================")
    print("CONTROL ROBOT:")
    print("   • Apasă tasta [F12] oricând pentru PAUZĂ / RELUARE")
    print("==================================================")
    print("Mută aplicația de contabilitate în prim-plan și pune cursorul pe câmpul 'Ziua'!")
    print("Robotul pornește în 5 secunde...")

    for i in range(5, 0, -1):
        print(f"{i}...")
        time.sleep(1)

    keyboard.add_hotkey('f12', change_pause)

    print("\nPornire completare din tastatură...\n")

    for t in transactions:
        while is_paused:
            time.sleep(0.5)

        description = t['descriere'].upper()

        target_tranz = ["+CRD", "+SSV", "COM.", "MICROSTAR/GENIUSIMM", "DOBANDA"]
        excluded_words = ["+CMS"]

        if any(x in description for x in target_tranz) and not any(e in description for e in excluded_words):
            print(f"Introduc: Ziua {t['data']} | Descriere: {t['descriere'][:25]}... | Suma: {t['suma']}")

            # 1. Write day field
            pyautogui.write(str(t['data']), interval=0.05)
            pyautogui.press("enter")

            # 2. Skip additional settings
            pyautogui.press("enter")
            pyautogui.press("enter")
            pyautogui.press("enter")
            pyautogui.press("enter")

            # 3. Manage sum
            if t['este_credit']:
                pyautogui.write(str(t['suma']), interval=0.05)
                pyautogui.press("enter")
            else:
                pyautogui.press("enter")  # Skip credit/incasare
                pyautogui.write(str(t['suma']), interval=0.05)
                pyautogui.press("enter")

            time.sleep(0.5)

            # 4. Manage transaction code
            if "+SSV" in description:
                pyautogui.write("5311", interval=0.05)
            elif "DOBANDA" in description:
                pyautogui.write("766", interval=0.05)
            elif t['este_credit']:
                pyautogui.write("5125", interval=0.05)
            else:
                pyautogui.write("627", interval=0.05)

            pyautogui.press("enter")
            pyautogui.press("esc")

            # Pause for older systems
            time.sleep(1)
            pyautogui.press("esc")

    keyboard.remove_hotkey('f12')
    print("\nAutomatizare finalizată cu succes!")

if __name__ == "__main__":
    if getattr(sys, 'frozen', False):
        executable_dir = os.path.dirname(sys.executable)
    else:
        executable_dir = os.path.dirname(os.path.abspath(__file__))

    db_dir = os.path.join(executable_dir, "output_json")
    json_path = None

    if len(sys.argv) >= 2:
        json_path = sys.argv[1]
    else:
        if not os.path.exists(db_dir):
            print(f"Eroare: Nu am găsit folderul 'output_json' în locația:\n   {db_dir}")
            input("\nApasă ENTER pentru a închide..."); sys.exit(1)

        json_files = [f for f in os.listdir(db_dir) if f.lower().endswith('.json')]

        if not json_files:
            print(f"Nu am găsit niciun fișier JSON în '{db_dir}'!")
            input("\nApasă ENTER pentru a închide..."); sys.exit(1)

        print("==================================================")
        print("     BAZĂ DE DATE TRANZACȚII - SELECTARE LUNĂ   ")
        print("==================================================")
        for idx, file_name in enumerate(json_files):
            print(f" [{idx + 1}] -> {file_name}")
        print("==================================================")

        while True:
            try:
                option = input("Introdu numărul fișierului pe care vrei să-l procesezi: ").strip()
                selected_index = int(option) - 1

                if 0 <= selected_index < len(json_files):
                    json_path = os.path.join(db_dir, json_files[selected_index])
                    break
                else:
                    print(f"Număr invalid! Te rog alege între 1 și {len(json_files)}.")
            except ValueError:
                print("Te rog introdu un număr valid (cifră).")

    run_RPA_from_json(json_path)
    input("\nProces finalizat! Apasă ENTER pentru a ieși...")