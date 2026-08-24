import json
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from google import genai
from pydantic import BaseModel, Field

load_dotenv()

app = FastAPI(title="DocuMind AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class EntityExtraction(BaseModel):
  document_type: str = Field(
      description="Type of document, e.g., Invoice, Contract, Meeting Notes,"
      " Report"
  )
  summary: str = Field(
      description="2-3 sentence executive summary of the content"
  )
  key_entities: list[str] = Field(
      description="Important names, companies, products, or locations mentioned"
  )
  action_items: list[str] = Field(
      description="List of action points or next steps extracted from text"
  )
  financial_data: list[str] = Field(
      description="Any mentioned amounts, currencies, or numerical metrics"
  )


class AnalyzeRequest(BaseModel):
  text: str
  language: str = "cs"  # 'cs' или 'en'


class ChatRequest(BaseModel):
  context: str
  question: str
  language: str = "cs"


@app.get("/")
def serve_home():
  return FileResponse("static/index.html")


@app.post("/api/analyze", response_model=EntityExtraction)
def analyze_document(req: AnalyzeRequest):
  if not req.text.strip():
    raise HTTPException(status_code=400, detail="Text cannot be empty")

  target_lang = "Czech" if req.language == "cs" else "English"

  prompt = f"""
    Analyze the following business text thoroughly.
    Extract key information strictly matching the requested schema.
    Ensure that the generated summary, document type, and action items are written in {target_lang}.
    
    TEXT:
    {req.text}
    """

  try:
    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": EntityExtraction,
        },
    )
    if response.parsed is not None:
      return response.parsed

    data = json.loads(response.text)
    return EntityExtraction(**data)
  except Exception as e:
    raise HTTPException(
        status_code=500, detail=f"LLM Processing Error: {str(e)}"
    )


@app.post("/api/chat")
def chat_with_document(req: ChatRequest):
  if not req.question.strip():
    raise HTTPException(status_code=400, detail="Question cannot be empty")

  target_lang = "Czech" if req.language == "cs" else "English"

  prompt = f"""
    You are an intelligent business assistant. Answer the user's question based strictly on the context provided below.
    Answer in {target_lang}.
    If the answer cannot be found in the context, state that politely.

    CONTEXT:
    {req.context}

    QUESTION:
    {req.question}
    """

  try:
    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt,
    )
    return {"answer": response.text}
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"LLM Error: {str(e)}")


if __name__ == "__main__":
  import uvicorn

  uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)