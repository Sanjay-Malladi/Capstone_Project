# InfraScope — full-stack capstone implementation

**Project title:** Cloud Infrastructure Sustainability Assessment for Adoption Decisions  
**Application:** InfraScope — Open-Source Infrastructure Insights

This package contains the React/Vite frontend and FastAPI/SQLAlchemy backend for repository assessment. It includes account registration/login, profile updates, public GitHub repository analysis, side-by-side comparison with a comparison Excel workbook, per-user analysis history with reopen/export/delete actions, single-repository Excel export, and a concise O1/O2 objective page.

## Important security and local setup notes

For safety, this ZIP intentionally does **not** include your local `.env`, database file, Python virtual environment, Node modules, GitHub token, or database password. Preserve your existing `backend/.env` when updating your current folder. If setting up a clean folder, copy `backend/.env.example` to `backend/.env` and enter your own local MySQL password and a fresh GitHub token.

The application is configured for your MySQL Workbench database `cloud225_db` by default. In `backend/.env`, use the connection pattern:

`DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@127.0.0.1:3306/cloud225_db?charset=utf8mb4`

If the password contains URL-special characters (such as `@`, `#`, `/`, or `:`), URL-encode them in the connection URL. Make sure the database exists in MySQL Workbench before starting the backend. The API creates application tables at startup; it does not create the database itself.

## Requirements
- Python 3.10+
- Node.js 20.19+ recommended for Vite 6
- MySQL 8+ and MySQL Workbench
- Internet access to the GitHub API
- GitHub personal access token recommended to reduce rate-limit issues

## Start the backend (Windows)
Open a terminal:

```cmd
cd backend
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Ensure `backend/.env` contains your MySQL URL, JWT secret, GitHub token (if used), and these allowed origins:

```dotenv
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174
```

Then run:

```cmd
python run.py
```

Verify `http://127.0.0.1:8000/health` and API docs at `http://127.0.0.1:8000/docs`.

## Start the frontend
In a second terminal:

```cmd
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite. The frontend can run at port 5173 or 5174; both are allowed by the backend's default CORS configuration. Login state is held in the current browser tab session; closing the tab ends the local session. The default API URL is `http://127.0.0.1:8000/api`.

## Current UI behavior\n- A new browser session opens on the login/register screen; successful login opens the overview welcome dashboard.\n- The top-right profile menu contains Profile, Settings, and Log out.\n- The sidebar contains only Overview, Repository analysis, Compare projects, Analysis history, and O1 & O2 objectives. No sidebar reference card or O2 checklist is included.\n- Analysis history supports opening saved records, exporting their Excel report, and deleting records.\n- Comparison results include a side-by-side table and a Download comparison Excel action.\n\n## GitHub token troubleshooting\nIf the app says GitHub rejected the configured token, the token in `backend/.env` is invalid, expired, revoked, or copied incorrectly. Create/copy a valid token in GitHub settings, put it on the `GITHUB_TOKEN=` line without angle brackets, quotes, or spaces around the value, then fully stop and restart the backend. Never share the token or commit `.env`. Public repositories can be analysed without a token until GitHub rate limits are reached.\n\n## Capstone objective traceability

The **O1 & O2 objectives** page explains the current CP1 objectives only. O3, O4, and O5 are CP2 work and are not presented as completed.

- **O1 — Validate problem, scope, evidence, and acceptance plan:** project framing and limitations are surfaced; the approved candidate-repository catalogue and reviewer sign-off still need to be attached.
- **O2 — Characterise maintainer distribution and release history:** implemented prototype collects contributor endpoint records, samples up to 300 recent commits, calculates active sampled authors, top-author share and HHI, and summarizes observed release dates/count/gaps.
- **O3 — Sustainability indicators independent of popularity:** implemented prototype calculates a transparent 0–100 heuristic using contributor breadth, sampled concentration, observed release volume, and latest release recency. Stars and forks are excluded from the score.
- **O4 — Predict maintenance continuity for adoption decisions:** exploratory only. The score maps to higher/mixed/lower observed-continuity signal bands. It is not a trained model, calibrated probability, or validated prediction.
- **O5 — Independently validate predictions:** not complete. Requires a labelled, time-separated evaluation dataset, a baseline comparison, appropriate metrics, and reproducible experiment records.

The objectives page includes a downloadable CSV planning template for O5. The template is not itself validation evidence.

## Metrics and interpretation

- **Popularity context:** stars and forks, displayed separately.
- **Contributor concentration:** active sampled commit authors, top contributor share, and Herfindahl–Hirschman Index (HHI) over the sampled commits.
- **Release history:** observed releases, release dates, average gap, and latest observed release age.
- **Sustainability indicator:** transparent heuristic (0–100) that excludes stars/forks; the score components and method are visible in results and Excel export.
- **Continuity band:** exploratory signal derived from the heuristic score, not a future-maintenance probability or adoption verdict.

### Sampling limitations
The backend collects up to 300 recent commits, up to 300 contributor endpoint records, and up to 200 releases. GitHub API pagination limits and anonymous contributors affect coverage. Average release gap may be uninformative for projects with few releases. These metrics describe observable signals; they do not establish security, quality, or future maintenance by themselves.

## API routes
- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `PATCH /api/auth/profile`
- `POST /api/repositories/analyze`, `POST /api/repositories/compare`
- `GET /api/history`, `GET /api/history/{id}`, `DELETE /api/history/{id}`
- `GET /api/repositories/{id}/export`
- `GET /api/project/objectives`
- `GET /health`, `GET /docs`

## Validation checklist before conference-paper claims
1. Run the app with the actual MySQL database and record the software versions/configuration.
2. Test registration/login, authorization boundaries, analysis, compare, history deletion, and Excel export.
3. Freeze a candidate-repository list and record collection dates/API sample limits.
4. Justify O3 score components and weights from the approved literature and project acceptance plan.
5. Define a future maintenance-continuity outcome and prediction horizon before building a predictive model.
6. Evaluate against an independent or time-separated labelled dataset and a baseline before claiming predictive accuracy.

This package has been syntax/build checked where possible in the packaging environment, but a live connection to your local MySQL server and live GitHub token cannot be verified from here. Please run the local checklist above before using experimental results in a conference paper.

## Fresh database option (destructive)

The root file `database_reset.sql` is optional. It drops and recreates `cloud225_db`; **all existing user accounts and analysis history in that database will be permanently deleted**. Back up first and run it only if a fresh start is intentional. Afterward start the backend; SQLAlchemy creates the application tables. The script does not contain credentials.

## Score display

The analysis result shows a prominent 0–100 gauge and a breakdown whose component maxima total 100: contributor breadth (30), contributor distribution (35), release volume (20), and release recency (15). The result is displayed as a percentage-style indicator (for example, 68/100 = 68%), not as probability of future maintenance. Stars and forks are popularity context only and are excluded from the score. The component definitions and weights are provisional prototype rules; freeze and justify them from the approved literature/acceptance plan before formal evaluation.
