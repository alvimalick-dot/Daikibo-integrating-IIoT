# Daikibo Industrials — IIoT Telemetry Normalizer

> **Deloitte Australia Virtual Experience Program**  
> Task: Unify two legacy IIoT telemetry formats into a single canonical schema.

---

## Project Structure

```
daikibo-iot/
├── main.py            # Conversion logic + unit tests
├── data-1.json        # Sample input — Format 1 (flat, slash-delimited location)
├── data-2.json        # Sample input — Format 2 (nested device, ISO 8601 timestamp)
├── data-result.json   # Target unified schema (expected output)
└── README.md          # This file
```

---

## Prerequisites

| Requirement | Version | Check |
|---|---|---|
| Python | 3.6 or higher | `python --version` or `python3 --version` |
| VS Code | Any recent version | — |
| Python extension for VS Code | Microsoft (ms-python.python) | Install from Extensions panel |

> **No third-party packages required.** The script uses only Python standard library modules (`json`, `unittest`, `datetime`).

---

## Setup in VS Code

### 1. Open the Project Folder

1. Launch **VS Code**
2. Go to **File → Open Folder**
3. Select the extracted `daikibo-iot` folder
4. Click **Open**

You should see all four files listed in the Explorer panel on the left.

---

### 2. Select a Python Interpreter

1. Press `Ctrl + Shift + P` to open the Command Palette
2. Type **"Python: Select Interpreter"** and press Enter
3. Choose the Python 3 interpreter from the list  
   *(usually shown as `Python 3.x.x` with a path like `/usr/bin/python3` or `C:\Python3x\python.exe`)*

> If no interpreter appears, make sure Python is installed and added to your system PATH.

---

### 3. Open the Terminal in VS Code

Go to **Terminal → New Terminal** (or press `` Ctrl + ` ``)

A terminal panel will open at the bottom, already pointed at your project folder.

---

## Running the Script

### Run with unit test output (recommended)

```bash
python main.py -v
```

**Expected output:**

```
test_dataType1 (__main__.TestSolution.test_dataType1)
Format 1 (flat, slash-delimited location) should match the target schema. ... ok
test_dataType2 (__main__.TestSolution.test_dataType2)
Format 2 (nested device, ISO 8601 timestamp) should match the target schema. ... ok
test_sanity (__main__.TestSolution.test_sanity)
Round-trip the expected result through JSON serialization. ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
```

All three tests passing confirms both format conversions produce the correct unified output.

---

### Run without verbose flag

```bash
python main.py
```

This runs silently on success and only prints output if a test fails.

---

### Alternative: Run via VS Code Play Button

1. Open `main.py` in the editor
2. Click the **▷ Run Python File** button in the top-right corner of the editor

> Note: This runs without the `-v` flag, so output will only appear if a test fails. Use the terminal with `-v` for full results.

---

## Troubleshooting

### `python` not recognized
Try `python3` instead:
```bash
python3 main.py -v
```

### `FileNotFoundError: data-1.json`
Make sure you opened the **folder** (not just the file) in VS Code. The terminal must be inside the `daikibo-iot/` directory. Confirm with:
```bash
# Windows
dir

# macOS / Linux
ls
```
You should see all four project files listed.

### Tests fail with wrong timestamp
Ensure you are using **Python 3.6+**. The `datetime.timezone.utc` used for correct UTC conversion is not available in Python 2.

---

## How It Works

| Format | Identifier | Timestamp | Location encoding |
|---|---|---|---|
| Format 1 | No `device` key | Integer (ms since epoch) | Slash-delimited string |
| Format 2 | Has `device` key | ISO 8601 UTC string | Top-level flat keys |
| **Unified** | — | Integer (ms since epoch) | Nested `location` object |

The `main()` function auto-detects the format and routes to the correct converter. To add support for a new format in the future, register a new converter in the `FORMAT_REGISTRY` dictionary in `main.py` — no other changes required.

---

*Daikibo Industrials · Deloitte Australia Virtual Experience*
