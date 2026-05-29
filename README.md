**AI Text-PDF Summarizer**

A lightweight FastAPI backend with a simple single-page frontend for submitting text or PDF files and receiving an AI-generated summary.

**Quick Start**
- **Install deps:**

```bash
pip install -r requirements.txt
```

- **Environment:** Create a `.env` file in the root folder with your API key for the model. The server client looks for either `OPENROUTER_API_KEY`:

```
OPENROUTER_API_KEY=your_key_here
```
Optional CORS configuration:

```
CORS_ALLOW_ORIGINS=http://localhost:5500,http://127.0.0.1:5500
```

Use `*` to allow all origins during development:

```
CORS_ALLOW_ORIGINS=*
```
- **Run server:**

```bash
cd server
uvicorn main:app --reload
```

**Backend endpoints**
- **POST** `/summarize/text` — JSON body: `{"text": "..."}`. Returns JSON with `summary` (string) and `bullets` (array).
- **POST** `/summarize/pdf` — multipart form with field `file` set to a PDF file. Returns same JSON structure.

Files of interest:
- **`server/main.py`**: FastAPI app and endpoints, using openrouter models.
- **`static/index.html`**: Frontend single-page app (dark responsive UI).
- **`.env`**: Environment variables (API keys).

**Frontend usage**
- Open `http://localhost:8000/` (or `http://localhost:8000/static/index.html`).
- Paste text or upload a PDF, then click **Summarize**. The result pane shows a paragraph summary and bullets when available.

**Response format (example)**

```json
{
  "summary": "A short 2-3 sentence summary...",
  "bullets": ["point 1", "point 2", "point 3"]
}
```

**Troubleshooting**
- If the frontend shows CORS or network errors, ensure you run the server from the `server` folder and open the URL on the same host.

**Notes**
- The project is intentionally minimal and designed for local demos. The frontend is a static single-file app at `static/index.html`.
