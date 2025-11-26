from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import google.generativeai as genai
from docx import Document
from pptx import Presentation
import tempfile
import os
from dotenv import load_dotenv
load_dotenv()

# ------------------ CONFIG ------------------

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables.")
genai.configure(api_key=GEMINI_API_KEY)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------ MODELS ------------------

class TemplateRequest(BaseModel):
    title: str
    topic: str
    doc_type: str
    slide_count: int | None = None

class FinalContentRequest(BaseModel):
    title: str
    slides: list[str]

class ExportRequest(BaseModel):
    title: str
    content: list[str]      # full written content (sections/slides)
    export_type: str        # "ppt" or "doc"


# ------------------ ROUTES ------------------

@app.post("/generate-outline")
def generate_outline(data: TemplateRequest):
    slide_count = data.slide_count if data.slide_count else "appropriate number of"

    prompt = f"""
    Create a structured outline for a {data.doc_type} document.
    Title: {data.title}
    Topic: {data.topic}
    Include: {slide_count} sections/slides.
    Keep it clean, formatted and numbered.
    """

    try:
        model = genai.GenerativeModel(model_name="models/gemini-2.5-flash")
        response = model.generate_content(prompt)
        text = response.text if hasattr(response, "text") else str(response)
        return {"outline": text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/generate-content")
def generate_content(data: FinalContentRequest):

    slides_text = "\n".join([f"{i+1}. {slide}" for i, slide in enumerate(data.slides)])
    
    prompt = f"""
    Generate detailed content for a final document based on the following outline.
    Title: {data.title}

    Sections:
    {slides_text}

    Provide full written content, not just bullet points.
    """

    try:
        model = genai.GenerativeModel(model_name="models/gemini-2.5-flash")
        response = model.generate_content(prompt)
        return {"content": response.text if hasattr(response, "text") else str(response)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ------------------ EXPORT (PPT & DOC) ------------------

@app.post("/export")
def export_file(data: ExportRequest):

    if data.export_type not in ["ppt", "doc"]:
        raise HTTPException(status_code=400, detail="Invalid export type")

    # ---------- PPT EXPORT ----------
    if data.export_type == "ppt":
        prs = Presentation()

        for section in data.content:
            slide = prs.slides.add_slide(prs.slide_layouts[1])

            # FIXED: title must be section title, not whole document title
            lines = section.split("\n", 1)
            slide.shapes.title.text = lines[0]

            # FIXED: add body if available
            if len(lines) > 1:
                slide.placeholders[1].text = lines[1]

        # FIXED: correct temp file creation
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pptx")
        prs.save(tmp.name)

        return FileResponse(
            tmp.name,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            filename=f"{data.title}.pptx"
        )

    # ---------- DOC EXPORT ----------
    if data.export_type == "doc":
        doc = Document()
        doc.add_heading(data.title, level=1)

        for i, section in enumerate(data.content, start=1):
            doc.add_heading(f"Section {i}", level=2)

            # SAFE CLEAN TEXT
            safe_text = section.replace("\r", "").replace("\x00", "")

            for line in safe_text.split("\n"):
                line = line.strip()
                if line:
                    doc.add_paragraph(line)

        # IMPORTANT FIX FOR WINDOWS:
        tmp_path = os.path.join(tempfile.gettempdir(), f"{data.title}.docx")
        doc.save(tmp_path)

        return FileResponse(
            tmp_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=f"{data.title}.docx"
        )
