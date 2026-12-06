# AI Test Generator — Frontend

Standalone React + Vite frontend for **AI Test Generator**, connected to the Python backend via the thin HTTP bridge (`../api_server.py`).

## Features

- **Drag & Drop + File Browser** accepting `.py` Python source files with clear format validation.
- **File Management**: preview selected file name/size, swap or remove the file before launching.
- **Light / Dark Theme**: instant theme switching via CSS variables with preference persisted in `localStorage`.
- **Responsive Design**: adapts cleanly across desktop, tablet, and mobile viewports.
- **Backend Bridge Integration**: `src/services/pipelineApi.js` connects to `POST /api/pipeline/run` (proxied to `http://127.0.0.1:8000` in Vite dev mode).

## Running Locally

Start the backend HTTP bridge from the project root (terminal 1):

```powershell
.venv\Scripts\python.exe api_server.py
```

Start the frontend dev server (terminal 2):

```powershell
cd frontend
npm install
npm run dev
```

Then open `http://localhost:5173/` in your browser.

Build for production:

```powershell
npm run build
```

## Configuration

Vite automatically proxies `/api/*` to `http://127.0.0.1:8000` during development.
For production or custom hosts, set `VITE_API_BASE_URL` in `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```
