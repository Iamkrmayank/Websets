## Exa Websets Python Demo

This repo contains a minimal Python script, `websets_demo.py`, that demonstrates how to use the Exa **Websets** API to:

- **Create** a webset based on a search query
- **Poll** until the webset is ready
- **Create an enrichment** for the items in the webset
- **Poll** until the enrichment is complete
- **Fetch and print** the enriched items

### 1. Prerequisites

- **Python 3.10+** installed and available on your `PATH`
- An **Exa API key**
- Recommended: a virtual environment (e.g. `python -m venv .venv` and then `.\.venv\Scripts\activate` on Windows)

Install dependencies:

```powershell
cd D:\Exa-Websets
pip install requests python-dotenv
```

### 2. Configuration (`EXA_API_KEY`)

The script expects your Exa API key in an environment variable named `EXA_API_KEY`.  
There are two easy ways to provide it.

- **Option A – `.env` file (recommended)**

  1. In the same folder as `websets_demo.py`, create a file named `.env`.
  2. Add your key (replace the value with your real key):

     ```text
     EXA_API_KEY=YOUR_EXA_API_KEY_HERE
     ```

  3. Save the file. On the next run, `python-dotenv` will load it automatically.

- **Option B – Set in PowerShell**

  ```powershell
  cd D:\Exa-Websets
  $env:EXA_API_KEY = "YOUR_EXA_API_KEY_HERE"
  ```

### 3. Running the Demo

From PowerShell (or your terminal of choice):

```powershell
cd D:\Exa-Websets
python websets_demo.py
```

The script will:

- Create a webset for the query **"AI startups in Bengaluru"**
- Poll until all searches in the webset are finished
- Create a text enrichment that extracts:
  - The official company website URL
  - A one-line summary of what the company does
- Poll until the enrichment is completed
- Print each item’s type, URL, and enrichment result to the console

### 4. Troubleshooting

- **Error:** `Missing EXA_API_KEY. Put it in .env or export it.`  
  - Ensure your `.env` file is in the same directory as `websets_demo.py`, or  
  - Set the variable in your current terminal session with:

    ```powershell
    $env:EXA_API_KEY = "YOUR_EXA_API_KEY_HERE"
    ```

- If you change the `.env` file and it still isn’t picked up, close and reopen your terminal, `cd` back into `D:\Exa-Websets`, and run `python websets_demo.py` again.


