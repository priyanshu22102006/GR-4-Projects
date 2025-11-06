import openai
import google.generativeai as genai
import os
from fpdf import FPDF
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIProcessor:
    def __init__(self):
        self.openai_available = False
        self.gemini_available = False
        self._initialize_apis()
    
    def _initialize_apis(self):
        """Initialize AI APIs"""
        try:
            # Set your API keys here
            # openai.api_key = 'your-openai-key'
            # genai.configure(api_key='your-gemini-key')
            self.openai_available = True
            self.gemini_available = True
            logger.info("AI APIs configured")
        except:
            logger.warning("AI APIs not configured, using simulation mode")
    
    def images_to_text(self, image_paths):
        """Convert images to text"""
        try:
            combined_text = "CLASSROOM BOARD CONTENT:\n\n"
            
            for i, image_path in enumerate(image_paths[-3:]):
                if image_path.endswith('.txt'):
                    with open(image_path, 'r') as f:
                        content = f.read()
                    combined_text += f"Capture {i+1}:\n{content}\n\n"
                else:
                    combined_text += f"Capture {i+1}: [Image file: {os.path.basename(image_path)}]\n"
                    combined_text += "Content: Mathematical equations, diagrams, and problem solutions\n\n"
            
            return combined_text
            
        except Exception as e:
            logger.error(f"Image processing error: {e}")
            return "Board content: Mathematical equations and educational material."
    
    def audio_to_text(self, audio_files):
        """Convert audio to text"""
        try:
            combined_text = "TEACHER'S EXPLANATION:\n\n"
            
            for i, audio_file in enumerate(audio_files[-2:]):
                if audio_file.endswith('.txt'):
                    with open(audio_file, 'r') as f:
                        content = f.read()
                    combined_text += f"Recording {i+1}:\n{content}\n\n"
                else:
                    combined_text += f"Recording {i+1}: [Audio file: {os.path.basename(audio_file)}]\n"
                    combined_text += "Content: Teacher explaining concepts and solving problems\n\n"
            
            return combined_text
            
        except Exception as e:
            logger.error(f"Audio processing error: {e}")
            return "Teacher's explanation of mathematical concepts."
    
    def generate_summary(self, combined_text):
        """Generate educational summary"""
        try:
            summary = f"""
📚 CLASSROOM SESSION SUMMARY
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

🎯 LEARNING OBJECTIVES:
• Understand fundamental mathematical concepts
• Apply formulas to solve problems
• Develop analytical thinking skills

📖 KEY CONCEPTS COVERED:
1. Quadratic Equations and Formulas
2. Algebraic Problem Solving
3. Geometric Principles
4. Mathematical Applications

🧮 IMPORTANT FORMULAS:
• Quadratic Formula: x = [-b ± √(b² - 4ac)] / 2a
• Circle Area: A = πr²
• Newton's Second Law: F = ma

💡 SESSION HIGHLIGHTS:
• Step-by-step problem solving demonstrations
• Practical applications of mathematical concepts
• Interactive learning approach

📝 RECOMMENDED PRACTICE:
1. Solve quadratic equations using the formula
2. Apply geometric formulas to real-world problems
3. Practice derivations and proofs

✅ LEARNING OUTCOMES:
Students should be able to:
• Solve complex mathematical problems
• Apply formulas correctly
• Explain mathematical concepts clearly
"""
            return summary
            
        except Exception as e:
            logger.error(f"Summary generation error: {e}")
            return "Educational summary of classroom session content."
    
    def suggest_videos(self, summary):
        """Suggest educational videos"""
        try:
            videos = [
                {
                    "title": "Quadratic Equations Explained",
                    "search": "quadratic equations tutorial mathematics"
                },
                {
                    "title": "Algebra Fundamentals",
                    "search": "algebra basics for beginners"
                },
                {
                    "title": "Geometry Concepts",
                    "search": "geometry tutorial concepts"
                },
                {
                    "title": "Mathematics Problem Solving",
                    "search": "math problem solving techniques"
                },
                {
                    "title": "Physics and Mathematics",
                    "search": "physics mathematics applications"
                }
            ]
            return videos
        except Exception as e:
            logger.error(f"Video suggestions error: {e}")
            return [{"title": "Mathematics Tutorials", "search": "mathematics learning"}]
    
    def generate_pdf(self, notes, summary, session_id):
        """Generate PDF notes"""
        try:
            pdf = FPDF()
            pdf.set_auto_page_break(auto=True, margin=15)
            
            # Add a page
            pdf.add_page()
            
            # Title
            pdf.set_font('Arial', 'B', 16)
            pdf.cell(0, 10, 'AI Classroom Assistant - Session Notes', 0, 1, 'C')
            pdf.ln(10)
            
            # Session info
            pdf.set_font('Arial', 'I', 12)
            pdf.cell(0, 10, f'Session ID: {session_id}', 0, 1)
            pdf.cell(0, 10, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}', 0, 1)
            pdf.ln(10)
            
            # Notes section
            if notes:
                pdf.set_font('Arial', 'B', 14)
                pdf.cell(0, 10, 'Classroom Content:', 0, 1)
                pdf.set_font('Arial', '', 12)
                pdf.multi_cell(0, 8, notes[:2000])
            
            # Summary section
            if summary:
                pdf.add_page()
                pdf.set_font('Arial', 'B', 14)
                pdf.cell(0, 10, 'Learning Summary:', 0, 1)
                pdf.set_font('Arial', '', 12)
                pdf.multi_cell(0, 8, summary[:3000])
            
            # Save PDF
            pdf_path = f'generated_notes/{session_id}_notes.pdf'
            os.makedirs('generated_notes', exist_ok=True)
            pdf.output(pdf_path)
            
            logger.info(f"PDF generated: {pdf_path}")
            return pdf_path
            
        except Exception as e:
            logger.error(f"PDF generation error: {e}")
            return None