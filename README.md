# AI RAG Website Handler

Narzędzie typu RAG (Retrieval-Augmented Generation) napisane w Pythonie. Aplikacja pobiera treść ze wskazanych stron internetowych, przetwarza ją na wektory przy użyciu modeli AI, a następnie pozwala na "rozmowę" z tą wiedzą.

## Wymagania

* Python 3.10+
* Zainstalowane biblioteki (z `requirements.txt`): `click`, `torch`, `transformers`, `sentence-transformers`, `requests`, `beautifulsoup4`.
* Opcjonalnie: Karta graficzna NVIDIA (dla trybu PRO).

## Instalacja

1. Aktywuj środowisko wirtualne (`venv`).
2. Zainstaluj zależności:

    pip install -r requirements.txt

## Instrukcja Użytkowania

Narzędzie obsługiwane jest z linii komend (CLI) poprzez plik `main.py`.

### 1. Przygotowanie Bazy Danych
Przed pierwszym użyciem (lub po usunięciu pliku bazy) należy utworzyć strukturę tabel:

    python main.py init-db

To polecenie utworzy plik bazy danych SQLite i przygotuje tabele na logi oraz wektory.

---

### 2. Pobieranie i Indeksowanie Stron (`check`)
To polecenie pobiera treści z linków zdefiniowanych w pliku, przetwarza je i zapisuje w bazie jako wektory.

**Podstawowe użycie:**

    python main.py check

**Dostępne flagi (opcje):**

| Flaga | Domyślnie | Opis |
| :--- | :--- | :--- |
| `--file <ścieżka>` | `baseUrlsList.txt` | Ścieżka do pliku tekstowego zawierającego listę URLi (jeden pod drugim). |
| `--ai-mode <tryb>` | `light` | Tryb modelu AI. Dostępne opcje: `manual`, `light`, `pro`. |

**Przykłady kombinacji:**

* Skanowanie z własnego pliku:
    
    python main.py check --file moje_strony.txt

* Skanowanie w trybie PRO (lepsza jakość, wymaga GPU/więcej RAM):
    
    python main.py check --ai-mode pro

* Skanowanie w trybie manualnym (testowym, bez AI):
    
    python main.py check --file test.txt --ai-mode manual

---

### 3. Zadawanie Pytań (`ask`)
To najważniejsza funkcja – pozwala zadać pytanie do zgromadzonej wiedzy. System znajdzie odpowiednie fragmenty i wygeneruje odpowiedź.

**Podstawowe użycie:**

    python main.py ask "Twoje pytanie tutaj"

*Pamiętaj o cudzysłowie, jeśli pytanie składa się z wielu słów!*

**Argumenty i flagi:**

| Argument / Flaga | Wymagany? | Domyślnie | Opis |
| :--- | :--- | :--- | :--- |
| `QUERY` | **TAK** | - | Treść pytania (w cudzysłowie). |
| `--limit <liczba>` | Nie | `3` | Liczba fragmentów kontekstu przekazanych do AI. |
| `--ai-mode <tryb>` | Nie | `light` | Tryb AI. **Musi być taki sam, jakiego użyto przy check!** |

**Przykłady kombinacji:**

* Zwiększenie liczby fragmentów (gdy odpowiedź jest mało precyzyjna):
    
    python main.py ask "Co to jest sieć neuronowa?" --limit 5

* Pytanie w trybie PRO (jeśli baza była skanowana w trybie pro):
    
    python main.py ask "Opisz architekturę Transformer" --ai-mode pro

* Kombinacja (tryb PRO + więcej kontekstu):
    
    python main.py ask "Wyjaśnij pojęcie RAG" --ai-mode pro --limit 10

---

### 4. Diagnostyka Bazy (`show`)
Wyświetla statystyki bazy danych – ile stron zostało zaindeksowanych i czy istnieją jakieś fragmenty wiedzy (wektory).

**Użycie:**

    python main.py show

---

## Opis Trybów AI (`--ai-mode`)

* **`light` (Domyślny):** Używa modelu `all-MiniLM-L6-v2` do wektorów i `TinyLlama` do generowania odpowiedzi. Szybki, działa na CPU, ale mniej precyzyjny.
* **`pro`:** Używa modelu `Qwen` (lub innego zdefiniowanego w `AiFactory`). Wymaga więcej pamięci RAM/VRAM, ale daje znacznie mądrzejsze odpowiedzi po polsku.
* **`manual`:** Tryb techniczny/testowy. Nie używa sieci neuronowych, a jedynie prostych algorytmów matematycznych. Służy do testowania bazy danych bez ładowania modeli AI.




# AI RAG Website Handler

A RAG (Retrieval-Augmented Generation) tool written in Python. The application scrapes content from specified websites, processes it into vectors using AI models, and then allows you to "chat" with that gathered knowledge.

## Requirements

* Python 3.10+
* Installed libraries (from `requirements.txt`): `click`, `torch`, `transformers`, `sentence-transformers`, `requests`, `beautifulsoup4`.
* Optional: NVIDIA Graphics Card (for PRO mode).

## Installation

1. Activate your virtual environment (`venv`).
2. Install dependencies:

    pip install -r requirements.txt

## Usage Instructions

The tool is operated via the command line (CLI) using the `main.py` file.

### 1. Database Preparation
Before first use (or after deleting the database file), you must create the table structure:

    python main.py init-db

This command creates the SQLite database file and prepares tables for logs and vectors.

---

### 2. Scraping and Indexing Websites (`check`)
This command downloads content from links defined in the file, processes it, and saves it to the database as vectors.

**Basic usage:**

    python main.py check

**Available flags (options):**

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--file <path>` | `baseUrlsList.txt` | Path to the text file containing the URL list (one per line). |
| `--ai-mode <mode>` | `light` | AI model mode. Available options: `manual`, `light`, `pro`. |

**Combination examples:**

* Scanning from a custom file:
    
    python main.py check --file my_pages.txt

* Scanning in PRO mode (better quality, requires GPU/more RAM):
    
    python main.py check --ai-mode pro

* Scanning in manual mode (test, no AI):
    
    python main.py check --file test.txt --ai-mode manual

---

### 3. Asking Questions (`ask`)
This is the core function – it allows you to query the gathered knowledge. The system finds relevant fragments and generates an answer.

**Basic usage:**

    python main.py ask "Your question here"

*Remember to use quotes if the question consists of multiple words!*

**Arguments and flags:**

| Argument / Flag | Required? | Default | Description |
| :--- | :--- | :--- | :--- |
| `QUERY` | **YES** | - | The content of the question (in quotes). |
| `--limit <number>` | No | `3` | Number of context fragments passed to the AI. |
| `--ai-mode <mode>` | No | `light` | AI Mode. **Must be the same as used during `check`!** |

**Combination examples:**

* Increasing fragment count (when the answer is vague):
    
    python main.py ask "What is a neural network?" --limit 5

* Question in PRO mode (if the database was scanned in pro mode):
    
    python main.py ask "Describe the Transformer architecture" --ai-mode pro

* Combination (PRO mode + more context):
    
    python main.py ask "Explain the concept of RAG" --ai-mode pro --limit 10

---

### 4. Database Diagnostics (`show`)
Displays database statistics – how many pages were indexed and if there are any knowledge fragments (vectors).

**Usage:**

    python main.py show

---

## AI Modes Description (`--ai-mode`)

* **`light` (Default):** Uses the `all-MiniLM-L6-v2` model for vectors and `TinyLlama` for generating answers. Fast, runs on CPU, but less precise.
* **`pro`:** Uses the `Qwen` model (or other defined in `AiFactory`). Requires more RAM/VRAM, but provides much smarter answers.
* **`manual`:** Technical/test mode. Does not use neural networks, only simple mathematical algorithms. Used for testing the database without loading AI models.