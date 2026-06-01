# IMD-WEBsite

Web UI wrapper to run the IMD AWS/ARG QC and report generator as a simple Flask site.

Quickstart
1. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Run the web app:

```bash
python web_app.py
```

3. Open http://localhost:5000 and upload CSV files (TN and optional Puducherry) to generate reports.

Files added:
- `imd_tool.py` — QC engine (original script).
- `web_app.py` — Flask wrapper.
- `templates/index.html` — simple upload form.
- `requirements.txt` — minimal Python deps.
