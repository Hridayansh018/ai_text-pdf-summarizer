from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from pypdf import PdfReader
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

import os, io, json

app = FastAPI(title="AI Text Summarizer")

load_dotenv()

# existing OpenAI/OpenRouter client (keeps current behaviour)
client = OpenAI(
    base_url = "https://openrouter.ai/api/v1",
    api_key = os.getenv("OPENROUTER_API_KEY")
)

cors_origins = os.getenv("CORS_ALLOW_ORIGINS")
if cors_origins:
    if cors_origins.strip() == "*":
        allow_origins = ["*"]
    else:
        allow_origins = [origin.strip() for origin in cors_origins.split(",") if origin.strip()]
else:
    allow_origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SYSTEM = """You are an expert summarizer. Return STRICT JSON:
{"summary": "<2-3 sentence paragraph>", "bullets": ["point 1", "point 2", "point 3", "point 4", "point 5"]}"""

class TextIn(BaseModel):
    text:str

class SummaryOut(BaseModel):
    summary:str
    bullets:list[str]

def summarize(text:str)->str:
    if not text.strip():
        raise HTTPException(400, "Empety Text")
    
    text = text[:15000]

    completion = client.chat.completions.create(
        model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Summarize:\n\n{text}"},
        ],
        response_format={"type": "json_object"},
        temperature=0.3
    )

    data = json.loads(completion.choices[0].message.content)
    return SummaryOut(**data)


# Mount a simple static frontend and serve index at root
STATIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "static"))
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=FileResponse)
def root_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.post("/summarize/text", response_model=SummaryOut)
def summarize_text(payload:TextIn):
    return summarize(payload.text)

@app.post("/summarize/pdf", response_model=SummaryOut)
async def summarize_pdf(file:UploadFile=File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files allowed")
    
    contents = await file.read()
    reader = PdfReader(io.BytesIO(contents))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    return summarize(text)