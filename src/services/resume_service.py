import pdfplumber
import spacy
import torch
from pathlib import Path
import re
from typing import Dict, List, Optional
from docx import Document
import tempfile

class ResumeParsingService:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"📄 Loading spaCy NLP model on {self.device}")
        
        # Load spaCy model with GPU support if available (but don't force it)
        try:
            if torch.cuda.is_available():
                spacy.prefer_gpu()  # Try to use GPU, but continue if not available
        except Exception:
            print("📄 spaCy GPU support not available, using CPU")
        
        self.nlp = spacy.load("en_core_web_sm")
        print(f"🧠 Resume parsing ready!")
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF using pdfplumber"""
        try:
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"PDF extraction failed: {str(e)}")
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX using python-docx"""
        try:
            doc = Document(file_path)
            text = []
            for paragraph in doc.paragraphs:
                text.append(paragraph.text)
            return "\n".join(text)
        except Exception as e:
            raise Exception(f"DOCX extraction failed: {str(e)}")
    
    def extract_contact_info(self, text: str) -> Dict:
        """Extract contact information using regex"""
        contact_info = {
            "emails": [],
            "phones": [],
            "linkedin": [],
            "github": []
        }
        
        # Email extraction
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        contact_info["emails"] = re.findall(email_pattern, text)
        
        # Phone extraction
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        contact_info["phones"] = re.findall(phone_pattern, text)
        
        # LinkedIn extraction
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        contact_info["linkedin"] = re.findall(linkedin_pattern, text)
        
        # GitHub extraction
        github_pattern = r'github\.com/[\w-]+'
        contact_info["github"] = re.findall(github_pattern, text)
        
        return contact_info
    
    def extract_skills(self, text: str) -> List[str]:
        """Extract skills using predefined skill patterns"""
        # Common technical skills to look for
        tech_skills = [
            "python", "java", "javascript", "react", "node.js", "fastapi", "django",
            "machine learning", "deep learning", "pytorch", "tensorflow", "sql",
            "mongodb", "postgresql", "aws", "azure", "docker", "kubernetes",
            "git", "linux", "html", "css", "bootstrap", "vue.js", "angular"
        ]
        
        found_skills = []
        text_lower = text.lower()
        
        for skill in tech_skills:
            if skill.lower() in text_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))
    
    def calculate_experience_years(self, text: str) -> float:
        """Estimate years of experience from resume text"""
        # Look for experience indicators
        experience_patterns = [
            r'(\d+)[\+\-\s]*years?\s+(?:of\s+)?experience',
            r'experience.*?(\d+)[\+\-\s]*years?',
            r'(\d+)[\+\-\s]*yrs?\s+(?:of\s+)?experience'
        ]
        
        years = []
        for pattern in experience_patterns:
            matches = re.findall(pattern, text.lower())
            years.extend([int(match) for match in matches if match.isdigit()])
        
        return max(years) if years else 0.0
    
    def parse_resume(self, file_path: str, file_type: str) -> Dict:
        """Main resume parsing function"""
        try:
            # Extract text based on file type
            if file_type == "pdf":
                text = self.extract_text_from_pdf(file_path)
            elif file_type == "docx":
                text = self.extract_text_from_docx(file_path)
            else:
                raise Exception(f"Unsupported file type: {file_type}")
            
            # Process with spaCy
            doc = self.nlp(text)
            
            # Extract structured information
            contact_info = self.extract_contact_info(text)
            skills = self.extract_skills(text)
            experience_years = self.calculate_experience_years(text)
            
            # Extract name (first PERSON entity found)
            name = "Unknown"
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    name = ent.text
                    break
            
            return {
                "success": True,
                "parsing_details": {
                    "file_type": file_type,
                    "text_length": len(text),
                    "device_used": str(self.device),
                    "gpu_accelerated": torch.cuda.is_available()
                },
                "extracted_data": {
                    "name": name,
                    "contact_info": contact_info,
                    "skills": skills,
                    "experience_years": experience_years,
                    "summary_stats": {
                        "total_skills_found": len(skills),
                        "estimated_experience": f"{experience_years} years",
                        "is_fresher": experience_years < 1
                    }
                },
                "raw_text_preview": text[:500] + "..." if len(text) > 500 else text
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "device_used": str(self.device)
            }
