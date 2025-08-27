import os
from pathlib import Path
import sys
import tempfile

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
import uvicorn
import torch

# Add the services directory to the path
sys.path.append(str(Path(__file__).parent))

from services.whisper_service import WhisperService
from services.resume_service import ResumeParsingService
from services.question_service import InterviewQuestionService

# Initialize FastAPI app
app = FastAPI(title="🚀 AI Interview Assistant - GPU Accelerated", version="2.0.0")

# Enable CORS for frontend-backend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set up templates
templates = Jinja2Templates(directory="src/templates")

# Initialize services (this will load models on startup)
print("🎤 Initializing Whisper service...")
whisper_service = WhisperService()

print("📄 Initializing Resume parsing service...")
resume_service = ResumeParsingService()

print("🤔 Initializing Question generation service...")
question_service = InterviewQuestionService()

# Check GPU availability on startup
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"🚀 AI Interview Assistant v2.0 starting on device: {device}")

if torch.cuda.is_available():
    print(f"🔥 GPU: {torch.cuda.get_device_name(0)}")
    print(f"💾 GPU Memory: {torch.cuda.get_device_properties(0).total_memory // 1024**2} MB")
    print(f"⚡ All AI models loaded with GPU acceleration!")

# Frontend routes
@app.get("/", include_in_schema=False)
async def root_redirect():
    """Redirect root to the main app"""
    return RedirectResponse(url="/app")

@app.get("/app", response_class=HTMLResponse)
async def serve_frontend(request: Request):
    """🌐 Serve the main frontend application"""
    return templates.TemplateResponse("index.html", {"request": request})

# API routes
@app.get("/gpu-status")
async def gpu_status():
    """📊 Comprehensive GPU status and memory monitoring"""
    if torch.cuda.is_available():
        return {
            "gpu_available": True,
            "gpu_name": torch.cuda.get_device_name(0),
            "gpu_memory_allocated": torch.cuda.memory_allocated(0),
            "gpu_memory_reserved": torch.cuda.memory_reserved(0),
            "gpu_memory_total": torch.cuda.get_device_properties(0).total_memory,
            "ai_services": {
                "whisper_model_info": whisper_service.get_model_info(),
                "resume_parsing_ready": True
            }
        }
    return {"gpu_available": False}

@app.post("/transcribe-audio")
async def transcribe_audio(file: UploadFile = File(...)):
    """🎤 GPU-accelerated audio transcription using Whisper on RTX 3050"""
    
    if not file.content_type.startswith('audio/'):
        raise HTTPException(status_code=400, detail="File must be an audio file")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
        try:
            content = await file.read()
            tmp_file.write(content)
            tmp_file.flush()
            
            result = whisper_service.transcribe_audio(tmp_file.name)
            result.update({
                "filename": file.filename,
                "file_size": len(content),
                "content_type": file.content_type,
                "processing_note": "⚡ Processed with RTX 3050 GPU acceleration"
            })
            
            return result
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")
        finally:
            if os.path.exists(tmp_file.name):
                os.unlink(tmp_file.name)

@app.post("/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    """📄 GPU-accelerated resume parsing and intelligent analysis"""
    
    # Validate file type
    allowed_types = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail="File must be a PDF or DOCX resume"
        )
    
    # Determine file type
    file_type = "pdf" if file.content_type == "application/pdf" else "docx"
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_type}") as tmp_file:
        try:
            content = await file.read()
            tmp_file.write(content)
            tmp_file.flush()
            
            # Parse resume with GPU acceleration
            result = resume_service.parse_resume(tmp_file.name, file_type)
            
            # Add file metadata
            result.update({
                "file_info": {
                    "filename": file.filename,
                    "file_size": len(content),
                    "content_type": file.content_type
                },
                "processing_note": "🧠 Processed with RTX 3050 GPU-accelerated NLP"
            })
            
            return result
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Resume parsing failed: {str(e)}")
        finally:
            if os.path.exists(tmp_file.name):
                os.unlink(tmp_file.name)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
