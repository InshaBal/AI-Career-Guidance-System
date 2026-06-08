🎯 AI CAREER GUIDANCE SYSTEM

The AI Career Guidance System is an intelligent AI-powered web application designed to guide students in building their careers. The system analyzes a user’s resume, evaluates skills, provides ATS scoring, suggests improvements, recommends job roles, and offers a complete career roadmap.
It also includes a mock interview system (voice + text) and a career chatbot assistant for personalized guidance.

🚀 Key Features
🔐 1. USER AUTHENCATION
Secure login system for users
Session-based access control


📄 2. RESUME UPLOAD & ANALYSIS
Upload resume (PDF/DOC format)
Extract key details:
Name
Education
Skills
Experience
AI-based resume parsing


📊 3. ATS SCORE ANALYSIS
Resume is evaluated using ATS (Applicant Tracking System) logic
Displays:
ATS Score (out of 100)
Missing keywords
Formatting issues
Improvement suggestions


💡 4. RESUME IMPROVEMENT SUGGESTIONS
Identifies weaknesses in resume
Suggests:
Better keywords
Skill improvements
Formatting corrections


💼 5. JOB RECOMMENDATIONS
Suggests relevant job roles based on skills and resume
Industry-based recommendations
Entry-level to advanced job matching


🧭 6. CAREER GUIDANCE ROADMAP GENERATOR
Provides step-by-step career guidance
Skills required for target job role
Learning path and resources


🧠 7. MOCK INTERVIEW SYSTEM
AI-based mock interview module
Supports:
🎤 Voice-based interview
💬 Text-based interview
Gives feedback on:
Answers quality
Confidence level
Accuracy
Improvement suggestions


🤖 8. CAREER CHATTBOT ASSISTANT
AI chatbot for career guidance
Users can ask questions like:
Career options
Skill suggestions
Job guidance
Provides instant AI responses


📁 9. DATA STORAGE
User data is stored in CSV file format
Stores:
User details
Resume analysis results
ATS score
Job suggestions


🚪 10. LOGOUT SYSTEM
Secure logout functionality
Ends user session safely


🛠️ TECH STACK
 Frontend: HTML, CSS, JavaScript
 Backend: Python (Flask / Django)
 AI/ML: NLP, Scikit-learn / TensorFlow
 Resume Parsing: PyPDF2 / pdfminer / spaCy
 Data Storage: CSV / SQLite
 Voice Module: SpeechRecognition / pyttsx3


⚙️ WORKFLOW
User logs into the system
Uploads resume
System extracts and analyzes resume data
ATS score is generated
Suggestions and improvements are shown
Job roles and career roadmap are recommended
User can take mock interview (voice/text)
AI chatbot provides career advice
Data is stored in CSV
User logs out



📂 PROJECT STRUCTURE

AI-Career-Guidance-System/
│
├── static/              # CSS, JS, Images
├── templates/          # HTML files
├── models/             # ML models
├── uploads/            # Resume files
├── app.py              # Main backend file
├── requirements.txt    # Dependencies
├── data.csv            # Stored user data
└── README.md




🔮 FUTURE IMPROVEMENTS
Integration with real job APIs (LinkedIn, Indeed)
Advanced AI chatbot (LLM-based)
Resume auto-builder feature
Live interview scoring using facial/emotion analysis
Multi-language support
