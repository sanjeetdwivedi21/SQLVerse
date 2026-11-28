# Claude handoff
Read this file first, then PROJECT_STATE.md; inspect files, git status, and run tests before edits.
Project: secure Olist English-to-SQL BI app. Stack: Python 3.11+, Streamlit, SQLite, SQLGlot, Pandas, Plotly, pytest.
Current: Phase 2 code authored; real CSV ingestion is pending.
Commands (PowerShell): `python -m pytest -q`; `python -m database.loader --raw-dir data/raw --db data/olist.sqlite`; `python -m database.verify --db data/olist.sqlite`.
Expected CSVs are under data/raw; generated DB data/olist.sqlite. Keep data and secrets out of Git.
Next task: run tests, verify downloaded filenames, ingest real data, verify counts/integrity, then start Phase 3 SQL validation.
Avoid unnecessary rewrites, do not claim real data success without evidence, and update state/log/handoff after work.
