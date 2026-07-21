# Legacy Accounting App (Omnidata's program - Romania) RPA Automation (for Windows systems)

**Automated Bank Statement Processing & Data Entry Utility**
An RPA (Robotic Process Automation) utility designed to parse bank statements in PDF format and automatically type them into a legacy desktop accounting application.

---

## Project Purpose

Manual data entry for bank statements in old accounting software is slow, repetitive, and prone to human error.

This project solves the problem using a **2-stage architecture**:
1. **Data Layer (Parser):** Reads PDF bank statements from a source directory, extracts transaction data, and structures them into clean JSON files.
2. **Execution Layer (RPA Robot):** Reads the structured JSON data and simulates keyboard strokes directly into the accounting software interface.

## Project Structure

```text
legacy-app-rpa-automation/
├── src/
│   ├── pdf_parser.py      # Parses PDFs from source directory and generates JSONs
│   └── main.py            # RPA script with interactive console menu & keyboard emulation
├── README.md              # Project documentation
└── .gitignore             # Ignores sensitive financial data and local builds
```

# Prerequisites
- Python 3.10+
- Required libraries: pypdf, pyautogui, keyboard, pyinstaller

# Environment Setup (Windows PowerShell)

## 1. Clone the repository
PowerShell
```
git clone [https://github.com/your-username/legacy-app-rpa-automation.git](https://github.com/your-username/legacy-app-rpa-automation.git)
cd legacy-app-rpa-automation
```

## 2. Create and activate a virtual environment
PowerShell
```
python -m venv .venv_win
.\.venv_win\Scripts\Activate.ps1
```

## 3. Install dependencies
PowerShell
```
pip install pypdf pyautogui keyboard pyinstaller
```

# Running the Scripts
- Step 1: Parse PDFs into JSONs
> Ensure you have a source folder with PDFs and run the parser:

PowerShell
```
python src/pdf_parser.py
```

- Step 2: Run the RPA Robot

PowerShell
```
python src/main.py
```