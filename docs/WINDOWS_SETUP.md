# Windows setup
## Optional now (local backup; workspace dataset already present)
Open https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce and follow docs/DATASET.md. Download/extract the project checkpoint to a stable folder such as %USERPROFILE%\Desktop\RetailIQ. Open PowerShell in that folder.

Install Python 3.12 x64 if not already present (https://www.python.org/downloads/). Git is optional until release (https://git-scm.com/download/win).

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe scripts\check_sources.py --output reports\generated\source_intake.json
```
No API keys, accounts beyond dataset access, paid services or GPU are needed.

## Before Phase 2 (local PostgreSQL if needed)
Official installer: https://www.postgresql.org/download/windows/
Use supported x64 PostgreSQL (target 17), PostgreSQL Server and pgAdmin; keep the default port 5432 unless occupied, record the local admin password privately. A dedicated least-privilege role and database setup will be supplied during ETL. Do not send passwords. Use .env locally. CSV exports are an alternate Power BI input, not proof of a PostgreSQL load.

## Before Phase 4 (required for actual native report)
Download free Power BI Desktop from https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop . Use Microsoft Store or official x64 installer on Windows; open it once and check it starts. No paid Power BI Service plan is required for local report authoring. Exact import/report instructions follow Phase 4. Desktop cannot be verified in the Linux execution environment.

## Phase 6
Authorize a GitHub connection and create/use RetailIQ only when release is ready; do not upload raw datasets or secrets. No portfolio changes until actual report validation.
