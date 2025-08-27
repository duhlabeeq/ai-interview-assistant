import torch
from sentence_transformers import SentenceTransformer
import random
from typing import List, Dict

class InterviewQuestionService:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"🤔 Loading question generation model on {self.device}")
        
        # Load sentence transformer for semantic analysis
        self.model = SentenceTransformer('all-MiniLM-L6-v2', device=self.device)
        print(f"💡 Question generation ready with GPU acceleration!")
    
    def generate_technical_questions(self, skills: List[str]) -> List[Dict]:
        """Generate technical questions based on extracted skills"""
        
        question_templates = {
            "python": [
                "Can you explain the difference between lists and tuples in Python?",
                "How do you handle exceptions in Python?",
                "What is the GIL in Python and how does it affect multithreading?"
            ],
            "machine learning": [
                "What's the difference between supervised and unsupervised learning?",
                "How do you prevent overfitting in machine learning models?",
                "Can you explain cross-validation and why it's important?"
            ],
            "javascript": [
                "What is the difference between == and === in JavaScript?",
                "Can you explain closures in JavaScript?",
                "How does asynchronous programming work in JavaScript?"
            ],
            "react": [
                "What are React hooks and why are they useful?",
                "Can you explain the component lifecycle in React?",
                "What is the virtual DOM and how does it work?"
            ],
            "fastapi": [
                "What are the advantages of FastAPI over Flask or Django?",
                "How do you handle dependency injection in FastAPI?",
                "Can you explain FastAPI's automatic API documentation?"
            ]
        }
        
        generated_questions = []
        
        for skill in skills:
            skill_lower = skill.lower()
            for template_skill, questions in question_templates.items():
                if template_skill in skill_lower:
                    selected_question = random.choice(questions)
                    generated_questions.append({
                        "skill": skill,
                        "question": selected_question,
                        "difficulty": "medium",
                        "type": "technical"
                    })
        
        # Add general questions
        general_questions = [
            "Tell me about a challenging project you've worked on recently.",
            "How do you stay updated with new technologies in your field?",
            "Describe a time when you had to learn a new technology quickly."
        ]
        
        for question in random.sample(general_questions, min(2, len(general_questions))):
            generated_questions.append({
                "skill": "general",
                "question": question,
                "difficulty": "general",
                "type": "behavioral"
            })
        
        return generated_questions[:8]  # Limit to 8 questions
    
    def analyze_question_relevance(self, resume_skills: List[str], job_requirements: List[str]) -> Dict:
        """Analyze how well resume skills match job requirements using GPU acceleration"""
        
        if not job_requirements:
            job_requirements = ["problem solving", "teamwork", "communication", "technical skills"]
        
        # Create embeddings for skills using GPU
        resume_embeddings = self.model.encode(resume_skills)
        job_embeddings = self.model.encode(job_requirements)
        
        # Calculate similarity scores
        similarities = torch.cosine_similarity(
            torch.tensor(resume_embeddings), 
            torch.tensor(job_embeddings), 
            dim=1
        )
        
        match_score = torch.mean(similarities).item()
        
        return {
            "overall_match_score": round(match_score * 100, 2),
            "device_used": str(self.device),
            "gpu_accelerated": torch.cuda.is_available(),
            "recommendation": "Strong match" if match_score > 0.7 else "Partial match" if match_score > 0.5 else "Weak match"
        }
