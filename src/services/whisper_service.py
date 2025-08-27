import whisper
import torch
import tempfile
import os
from pathlib import Path

class WhisperService:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"🎤 Loading Whisper model on {self.device}")
        self.model = whisper.load_model("base", device=self.device)
        print(f"🔥 Whisper ready on RTX 3050!")
    
    def transcribe_audio(self, audio_file_path: str) -> dict:
        """Transcribe audio file using GPU-accelerated Whisper"""
        try:
            result = self.model.transcribe(audio_file_path)
            return {
                "success": True,
                "transcription": result["text"],
                "language": result["language"],
                "segments": result["segments"],
                "device_used": str(self.device)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "device_used": str(self.device)
            }
    
    def get_model_info(self) -> dict:
        """Get information about loaded Whisper model"""
        return {
            "model_name": "base",
            "device": str(self.device),
            "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "No GPU",
            "gpu_memory": f"{torch.cuda.get_device_properties(0).total_memory // 1024**2} MB" if torch.cuda.is_available() else "N/A"
        }
