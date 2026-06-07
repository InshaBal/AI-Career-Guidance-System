import re
import io
import json
import logging
from typing import Dict, List, Tuple, Any

# Optional imports handled gracefully
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    import docx
except ImportError:
    docx = None

try:
    import google.generativeai as genai
except ImportError:
    genai = None

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Dictionary of technical skills to match against
SKILLS_DICTIONARY = {
    # Programming Languages
    "python": "Python", "javascript": "JavaScript", "js": "JavaScript", "typescript": "TypeScript", "ts": "TypeScript",
    "java": "Java", "c++": "C++", "cpp": "C++", "c#": "C#", "c": "C", "ruby": "Ruby", "php": "PHP",
    "go": "Go", "golang": "Go", "rust": "Rust", "kotlin": "Kotlin", "swift": "Swift", "r": "R", "html": "HTML",
    "css": "CSS", "sql": "SQL", "nosql": "NoSQL", "bash": "Bash", "shell": "Shell", "powershell": "PowerShell",
    # Frameworks & Libraries
    "react": "React", "reactjs": "React", "angular": "Angular", "vue": "Vue.js", "vuejs": "Vue.js",
    "node": "Node.js", "nodejs": "Node.js", "express": "Express", "django": "Django", "flask": "Flask",
    "fastapi": "FastAPI", "spring": "Spring Boot", "spring boot": "Spring Boot", "laravel": "Laravel",
    "jquery": "jQuery", "bootstrap": "Bootstrap", "tailwind": "TailwindCSS", "nextjs": "Next.js",
    # Data Science & ML
    "pandas": "Pandas", "numpy": "NumPy", "scipy": "SciPy", "scikit-learn": "Scikit-Learn", "sklearn": "Scikit-Learn",
    "tensorflow": "TensorFlow", "pytorch": "PyTorch", "keras": "Keras", "opencv": "OpenCV", "nltk": "NLTK",
    "spacy": "spaCy", "tableau": "Tableau", "powerbi": "PowerBI", "power bi": "PowerBI", "matplotlib": "Matplotlib",
    "seaborn": "Seaborn", "statistics": "Statistics", "probability": "Probability", "data analysis": "Data Analysis",
    "machine learning": "Machine Learning", "deep learning": "Deep Learning", "nlp": "Natural Language Processing",
    "computer vision": "Computer Vision", "data visualization": "Data Visualization",
    # Cloud & DevOps
    "aws": "AWS", "amazon web services": "AWS", "azure": "Azure", "gcp": "GCP", "google cloud": "GCP",
    "docker": "Docker", "kubernetes": "Kubernetes", "k8s": "Kubernetes", "terraform": "Terraform",
    "ansible": "Ansible", "jenkins": "Jenkins", "git": "Git", "github": "GitHub", "gitlab": "GitLab",
    "ci/cd": "CI/CD", "cicd": "CI/CD", "linux": "Linux", "nginx": "Nginx", "apache": "Apache",
    # Databases
    "mongodb": "MongoDB", "postgresql": "PostgreSQL", "postgres": "PostgreSQL", "mysql": "MySQL",
    "sqlite": "SQLite", "redis": "Redis", "cassandra": "Cassandra", "oracle": "Oracle", "dbms": "DBMS",
    # Concepts
    "dsa": "DSA", "data structures": "DSA", "algorithms": "Algorithms", "system design": "System Design",
    "oops": "OOPs", "object oriented programming": "OOPs", "rest api": "REST API", "graphql": "GraphQL",
    "microservices": "Microservices", "agile": "Agile", "scrum": "Scrum",
    # Cyber Security
    "cryptography": "Cryptography", "wireshark": "Wireshark", "penetration testing": "Penetration Testing",
    "pentesting": "Penetration Testing", "ethical hacking": "Ethical Hacking", "siem": "SIEM",
    "firewall": "Firewalls", "firewalls": "Firewalls", "networking": "Networking", "subnetting": "Subnetting",
    "tcp/ip": "TCP/IP", "security auditing": "Security Auditing"
}

# Career Tracks Database
CAREER_DATA = {
    "Software Engineering": {
        "required_skills": ["Python", "Java", "DSA", "SQL", "Git", "GitHub", "System Design", "OOPs", "DBMS"],
        "roles": [
            {"title": "Software Developer", "skills": ["Python", "DSA", "Git"], "desc": "Design and build scalable desktop/web applications and core services.", "eligibility": "B.Tech/BE/BCA/MCA in CS/IT or related field, or equivalent self-taught portfolio."},
            {"title": "Python Developer", "skills": ["Python", "SQL", "OOPs"], "desc": "Write clean, robust backend logic and manage databases.", "eligibility": "B.Tech/BE/BSc/BCA with strong Python programming fundamentals."},
            {"title": "Backend Engineer", "skills": ["Java", "System Design", "SQL", "DBMS"], "desc": "Design, implement, and maintain the server-side logic and database architecture.", "eligibility": "B.Tech/BE/MCA with backend framework knowledge."}
        ],
        "salaries": {
            "Fresher": "₹4–8 LPA",
            "Mid-level": "₹8–16 LPA",
            "Senior": "₹16–30+ LPA"
        },
        "roadmap": [
            {"phase": "Phase 1", "title": "Programming & OOPs", "topic": "Learn Python or Java deeply, along with Object-Oriented Programming (OOP) principles."},
            {"phase": "Phase 2", "title": "Data Structures & Algorithms", "topic": "Master arrays, linked lists, stacks, queues, trees, graphs, sorting, searching, and recursion."},
            {"phase": "Phase 3", "title": "Databases & SQL", "topic": "Learn relational databases, write SQL queries, design schemas, and understand transaction ACID properties."},
            {"phase": "Phase 4", "title": "Version Control & Collaboration", "topic": "Master Git basics, branch management, pull requests, and GitHub workflows."},
            {"phase": "Phase 5", "title": "System Design & Projects", "topic": "Build 2 full-scale projects, understand API designs, and learn fundamental System Design patterns."}
        ]
    },
    "AI/ML": {
        "required_skills": ["Python", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "SQL", "Pandas", "NumPy", "Statistics", "Scikit-Learn"],
        "roles": [
            {"title": "AI Engineer", "skills": ["Python", "Deep Learning", "PyTorch", "TensorFlow"], "desc": "Train and deploy deep learning models, specializing in NLP or Computer Vision.", "eligibility": "B.Tech/BE/MS/M.Tech in CS/AI/Data Science; strong mathematical foundation."},
            {"title": "Machine Learning Engineer", "skills": ["Python", "Machine Learning", "Scikit-Learn", "NumPy"], "desc": "Design ML pipelines, clean data, train statistical models, and optimize models.", "eligibility": "B.Tech/BE/BSc in CS, Statistics, or Math with strong ML foundation."}
        ],
        "salaries": {
            "Fresher": "₹6–12 LPA",
            "Mid-level": "₹12–22 LPA",
            "Senior": "₹22–45+ LPA"
        },
        "roadmap": [
            {"phase": "Phase 1", "title": "Python & Data Manipulation", "topic": "Learn Python, NumPy, Pandas, and basic data cleaning techniques."},
            {"phase": "Phase 2", "title": "Math & Statistics for ML", "topic": "Learn Linear Algebra, Calculus, Probability, and Descriptive/Inferential Statistics."},
            {"phase": "Phase 3", "title": "Classical Machine Learning", "topic": "Master Scikit-Learn, regression, decision trees, random forests, SVMs, and evaluation metrics."},
            {"phase": "Phase 4", "title": "Deep Learning Foundations", "topic": "Understand neural networks, backpropagation, and choose PyTorch or TensorFlow for projects."},
            {"phase": "Phase 5", "title": "Advanced Topics & Deployment", "topic": "Build NLP/Vision projects, learn HuggingFace transformers, and learn model hosting/deployment."}
        ]
    },
    "Data Science": {
        "required_skills": ["Python", "SQL", "Tableau", "Pandas", "Machine Learning", "Statistics", "Data Visualization", "PowerBI", "NumPy", "Excel"],
        "roles": [
            {"title": "Data Scientist", "skills": ["Python", "Machine Learning", "Statistics"], "desc": "Analyze complex datasets, build predictive models, and drive business decision-making.", "eligibility": "B.Tech/BE/M.Tech/MBA with strong analytical skills and statistical background."},
            {"title": "Data Analyst", "skills": ["SQL", "Pandas", "Tableau", "PowerBI"], "desc": "Visualize data, compile reports, perform SQL queries, and clean raw data.", "eligibility": "BCA/BSc/B.Tech/B.Com with proficiency in SQL and visualization tools."},
            {"title": "BI Analyst", "skills": ["SQL", "PowerBI", "Excel"], "desc": "Design dashboards and reporting templates to track key company performance indicators.", "eligibility": "Graduation in any analytical field with PowerBI/Tableau expertise."}
        ],
        "salaries": {
            "Fresher": "₹5–10 LPA",
            "Mid-level": "₹10–18 LPA",
            "Senior": "₹18–35+ LPA"
        },
        "roadmap": [
            {"phase": "Phase 1", "title": "Python & Advanced SQL", "topic": "Master core Python structures and write complex SQL joins, subqueries, and window functions."},
            {"phase": "Phase 2", "title": "Statistics & Exploratory Data Analysis", "topic": "Master Pandas, NumPy, hypothesis testing, and exploratory data analysis (EDA)."},
            {"phase": "Phase 3", "title": "Data Visualization & Dashboards", "topic": "Learn BI tools like Tableau or PowerBI to build interactive reports and present insights."},
            {"phase": "Phase 4", "title": "Practical Machine Learning", "topic": "Learn basic predictive modeling (linear/logistic regression, clustering, classification)."},
            {"phase": "Phase 5", "title": "Projects & Communication", "topic": "Create end-to-end data storytelling projects on GitHub, and practice explaining findings to non-tech audiences."}
        ]
    },
    "Web Development": {
        "required_skills": ["HTML", "CSS", "JavaScript", "React", "Node.js", "Express", "MongoDB", "SQL", "Git", "TailwindCSS"],
        "roles": [
            {"title": "Frontend Developer", "skills": ["HTML", "CSS", "JavaScript", "React"], "desc": "Build responsive, high-performance user interfaces and coordinate design implementations.", "eligibility": "B.Tech/BCA/BSc or equivalent self-taught portfolio in frontend engineering."},
            {"title": "Backend Developer", "skills": ["Node.js", "Express", "MongoDB", "SQL"], "desc": "Write REST APIs, establish database links, and construct backend architectures.", "eligibility": "B.Tech/BE/MCA with backend skills."},
            {"title": "Full Stack Developer", "skills": ["React", "Node.js", "Express", "MongoDB"], "desc": "Own both client and server-side components, handling features end-to-end.", "eligibility": "B.Tech/BE/BCA/MCA with comprehensive web projects."}
        ],
        "salaries": {
            "Fresher": "₹4–8 LPA",
            "Mid-level": "₹8–15 LPA",
            "Senior": "₹15–28+ LPA"
        },
        "roadmap": [
            {"phase": "Phase 1", "title": "Web Basics", "topic": "Learn HTML5, CSS3 layout techniques (Flexbox, Grid), and modern JavaScript ES6+ basics."},
            {"phase": "Phase 2", "title": "Modern Frontend Framework", "topic": "Master React (components, hooks, state, router, and TailwindCSS for styling)."},
            {"phase": "Phase 3", "title": "Backend & Server-side Development", "topic": "Learn Node.js, Express framework, and building RESTful APIs."},
            {"phase": "Phase 4", "title": "Databases", "topic": "Learn SQL (PostgreSQL/MySQL) and NoSQL (MongoDB) database management."},
            {"phase": "Phase 5", "title": "Git, Testing & Deployment", "topic": "Understand Git, write basic unit tests, and deploy web applications on platforms like Vercel or Netlify."}
        ]
    },
    "Cyber Security": {
        "required_skills": ["Linux", "Networking", "Penetration Testing", "Cryptography", "Wireshark", "Ethical Hacking", "Python", "SIEM", "Firewalls", "Security Auditing"],
        "roles": [
            {"title": "Cyber Security Analyst", "skills": ["Networking", "SIEM", "Firewalls"], "desc": "Monitor network traffic, identify threat vectors, and implement defensive measures.", "eligibility": "B.Tech/BE/BSc with Security certifications (CompTIA Security+, CEH)."},
            {"title": "Penetration Tester", "skills": ["Linux", "Penetration Testing", "Ethical Hacking", "Wireshark"], "desc": "Perform vulnerability assessments, ethical hacking, and report security loops.", "eligibility": "B.Tech/MCA with strong hands-on hacking skills (OSCP preferred)."},
            {"title": "Security Engineer", "skills": ["Cryptography", "Linux", "Python"], "desc": "Design and build secure systems, implement cryptography, and enforce security policies.", "eligibility": "B.Tech/BE in Computer Science or Cyber Security."}
        ],
        "salaries": {
            "Fresher": "₹4–9 LPA",
            "Mid-level": "₹9–17 LPA",
            "Senior": "₹17–32+ LPA"
        },
        "roadmap": [
            {"phase": "Phase 1", "title": "Networking & Operating Systems", "topic": "Learn TCP/IP, DNS, OSI Model, Subnetting, and gain strong Linux command line skills."},
            {"phase": "Phase 2", "title": "Security Foundations & Python", "topic": "Learn security principles, scripting with Python for automation, and standard security policies."},
            {"phase": "Phase 3", "title": "Ethical Hacking & Tools", "topic": "Learn Kali Linux, Nmap, Wireshark, Metasploit, and basic vulnerability scanning."},
            {"phase": "Phase 4", "title": "Defense & Monitoring", "topic": "Learn Firewalls, Intrusion Detection Systems (IDS/IPS), and SIEM tools like Splunk."},
            {"phase": "Phase 5", "title": "Certifications & Practical labs", "topic": "Earn CompTIA Security+ or CEH, and practice on platforms like TryHackMe or HackTheBox."}
        ]
    },
    "Cloud Computing": {
        "required_skills": ["AWS", "Docker", "Kubernetes", "Linux", "Terraform", "CI/CD", "Azure", "GCP", "Bash", "YAML"],
        "roles": [
            {"title": "Cloud Engineer", "skills": ["AWS", "Linux", "Docker"], "desc": "Deploy and manage infrastructure on public cloud platforms, ensuring uptime.", "eligibility": "B.Tech/BE/BSc/BCA with Cloud Certification (AWS/Azure Associate)."},
            {"title": "DevOps Engineer", "skills": ["Docker", "Kubernetes", "Terraform", "CI/CD"], "desc": "Automate build and deployment pipelines, maintain infrastructure as code.", "eligibility": "B.Tech/BE/MCA with knowledge of Docker, Kubernetes, and CI/CD pipelines."},
            {"title": "Cloud Architect", "skills": ["AWS", "Azure", "Terraform"], "desc": "Design secure, resilient, and cost-effective cloud architectures for large systems.", "eligibility": "B.Tech/BE/M.Tech with 5+ years IT experience and cloud architect certifications."}
        ],
        "salaries": {
            "Fresher": "₹5–10 LPA",
            "Mid-level": "₹10–18 LPA",
            "Senior": "₹18–35+ LPA"
        },
        "roadmap": [
            {"phase": "Phase 1", "title": "Linux & Networking Foundations", "topic": "Master Linux administration, bash scripting, and core networking (VPCs, subnets, routers)."},
            {"phase": "Phase 2", "title": "Cloud Providers (AWS/Azure)", "topic": "Learn AWS or Azure core services (EC2/VM, S3/Blob, IAM, RDS, Lambda)."},
            {"phase": "Phase 3", "title": "Containers & Microservices", "topic": "Learn Docker to containerize applications, manage Dockerfiles, and compose environments."},
            {"phase": "Phase 4", "title": "Infrastructure as Code & Orchestration", "topic": "Master Terraform for defining infrastructure and Kubernetes for container orchestration."},
            {"phase": "Phase 5", "title": "CI/CD & Monitoring", "topic": "Build automation pipelines (GitHub Actions/Jenkins) and monitor systems with Prometheus/Grafana."}
        ]
    }
}

# ----------------- PARSING UTILITIES -----------------

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts text from PDF bytes using pypdf."""
    if not PdfReader:
        logger.error("pypdf is not installed.")
        return ""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        logger.error(f"Error parsing PDF: {e}")
        return ""

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extracts text from DOCX bytes using python-docx."""
    if not docx:
        logger.error("python-docx is not installed.")
        return ""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text
    except Exception as e:
        logger.error(f"Error parsing DOCX: {e}")
        return ""

# Heuristic Resume Parser
def heuristics_parse(text: str) -> Dict[str, Any]:
    """Uses custom rules and regex to extract key components from resume text."""
    # Clean text slightly
    clean_text = re.sub(r'\s+', ' ', text).strip()
    
    # 1. Extract Name
    name = "Candidate Name"
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    ignore_keywords = ["resume", "cv", "curriculum", "vitae", "profile", "contact", "email", "phone", "address", "about"]
    for line in lines[:5]:
        lower_line = line.lower()
        if any(kw in lower_line for kw in ignore_keywords):
            continue
        if "@" in line or "http" in lower_line or "www." in lower_line or "/" in line:
            continue
        if re.match(r"^[a-zA-Z\s\.\-\']+$", line) and 1 <= len(line.split()) <= 4 and len(line) < 40:
            name = line
            break
            
    # 2. Contact Details (Email, Phone, Github, Linkedin)
    email = ""
    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text)
    if email_match:
        email = email_match.group(0)
    
    phone = ""
    phone_match = re.search(r"(?:(?:\+|0{0,2})91[\s\-]*)?[6-9]\d{9}|(?:\d{3}[\s\-]*){2}\d{4}", text)
    if phone_match:
        phone = phone_match.group(0)
        
    linkedin = ""
    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w\-\_]+/?", text, re.IGNORECASE)
    if linkedin_match:
        linkedin = linkedin_match.group(0)
        
    github = ""
    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[\w\-\_]+/?", text, re.IGNORECASE)
    if github_match:
        github = github_match.group(0)
        
    # 3. Skills Extraction
    found_skills = set()
    text_lower = text.lower()
    for skill_key, skill_name in SKILLS_DICTIONARY.items():
        pattern = r"\b" + re.escape(skill_key) + r"\b"
        if re.search(pattern, text_lower):
            found_skills.add(skill_name)
    skills = sorted(list(found_skills))
    
    # 4. Education Extraction
    education = []
    degree_keywords = [
        "b.tech", "m.tech", "b.e", "m.e", "btech", "mtech", "bca", "mca", "bsc", "msc", 
        "bachelor", "master", "ph.d", "phd", "degree", "university", "college", "school",
        "secondary", "intermediate"
    ]
    for line in lines:
        line_lower = line.lower()
        if any(kw in line_lower for kw in degree_keywords) and len(line.strip()) > 8:
            item = line.strip()
            if len(item) > 120:
                item = item[:120] + "..."
            education.append(item)
            if len(education) >= 3:
                break
    if not education:
        education = ["Bachelor of Engineering / Technology (Not specified in text)"]

    # 5. Experience Extraction
    experience = []
    current_exp = []
    in_exp_section = False
    exp_headers = ["experience", "work history", "employment", "professional experience", "work experience", "job history"]
    section_boundaries = ["projects", "skills", "education", "certifications", "interests", "languages", "profile", "summary"]
    
    for line in lines:
        line_strip = line.strip()
        if not line_strip:
            continue
        line_lower = line_strip.lower()
        
        if any(h == line_lower or h in line_lower for h in exp_headers) and len(line_strip) < 30:
            in_exp_section = True
            continue
        if in_exp_section and any(b in line_lower for b in section_boundaries) and len(line_strip) < 30:
            in_exp_section = False
            if current_exp:
                experience.append(" ".join(current_exp))
                current_exp = []
            continue
            
        if in_exp_section:
            if line_strip.startswith(("-", "*", "•")) or (re.match(r"^\d+\.", line_strip)):
                if current_exp:
                    experience.append(" ".join(current_exp))
                    current_exp = []
                current_exp.append(line_strip.lstrip("-*•0123456789. "))
            else:
                current_exp.append(line_strip)
                
    if current_exp:
        experience.append(" ".join(current_exp))
        
    cleaned_exp = []
    for exp in experience:
        exp_clean = exp.strip()
        if len(exp_clean) > 20:
            # truncate nicely
            cleaned_exp.append(exp_clean[:140] + ("..." if len(exp_clean) > 140 else ""))
            
    if not cleaned_exp:
        cleaned_exp = ["Software Engineer Intern: Assisted in software development, coding, and debugging."]
        
    # 6. Projects Extraction
    projects = []
    current_project = []
    in_project_section = False
    project_headers = ["projects", "academic projects", "personal projects", "key projects", "development projects"]
    
    for line in lines:
        line_strip = line.strip()
        if not line_strip:
            continue
        line_lower = line_strip.lower()
        
        if any(h == line_lower or h in line_lower for h in project_headers) and len(line_strip) < 30:
            in_project_section = True
            continue
        if in_project_section and any(b in line_lower for b in ["experience", "work history", "skills", "education", "certifications", "interests", "languages"]) and len(line_strip) < 30:
            in_project_section = False
            if current_project:
                projects.append(" ".join(current_project))
                current_project = []
            continue
            
        if in_project_section:
            if line_strip.startswith(("-", "*", "•")) or (re.match(r"^\d+\.", line_strip)):
                if current_project:
                    projects.append(" ".join(current_project))
                    current_project = []
                current_project.append(line_strip.lstrip("-*•0123456789. "))
            else:
                current_project.append(line_strip)
                
    if current_project:
        projects.append(" ".join(current_project))
        
    cleaned_projects = []
    for proj in projects:
        proj_clean = proj.strip()
        if len(proj_clean) > 20:
            cleaned_projects.append(proj_clean[:140] + ("..." if len(proj_clean) > 140 else ""))
            
    if not cleaned_projects:
        cleaned_projects = ["E-Commerce Application: Developed transactional backend and cart management components."]
        
    # 7. Certifications Extraction
    certs = []
    cert_keywords = ["certified", "certification", "aws", "gcp", "azure", "kubernetes", "cisco", "ccna", "coursera", "udemy", "nptel"]
    for line in lines:
        line_lower = line.lower()
        if any(kw in line_lower for kw in cert_keywords) and len(line.strip()) > 5:
            if len(line.strip()) < 50:
                certs.append(line.strip())
            else:
                certs.append(line.strip()[:60] + "...")
            if len(certs) >= 3:
                break
    if not certs:
        certs = ["Udemy: Programming Bootcamp Certification"]

    return {
        "name": name,
        "email": email or "email@example.com",
        "phone": phone or "+91 99999-99999",
        "linkedin": linkedin or "linkedin.com/in/username",
        "github": github or "github.com/username",
        "skills": skills,
        "education": education[:3],
        "experience": cleaned_exp[:3],
        "projects": cleaned_projects[:3],
        "certifications": certs[:3]
    }

# Gemini AI Parser (Alternative if API key provided)
def gemini_parse(text: str, api_key: str) -> Dict[str, Any]:
    """Prompts Gemini to parse the resume text and returns a structured JSON."""
    if not genai:
        logger.error("google-generativeai is not installed.")
        return heuristics_parse(text)
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        prompt = f"""
        Analyze the following resume text and extract the information. 
        You must return ONLY a valid JSON object matching the following structure. Do not include markdown code block formatting or extra comments outside the JSON.
        
        JSON Structure:
        {{
            "name": "Full Name",
            "email": "email@example.com",
            "phone": "+91 XXXXX-XXXXX",
            "linkedin": "linkedin link or empty",
            "github": "github link or empty",
            "skills": ["Skill1", "Skill2", ...],
            "education": ["Education details 1", "Education details 2"],
            "experience": ["Role description 1", "Role description 2"],
            "projects": ["Project description 1", "Project description 2"],
            "certifications": ["Cert 1", "Cert 2"]
        }}
        
        Resume text:
        {text}
        """
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Clean JSON wrappers if model adds them
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        return json.loads(response_text)
    except Exception as e:
        logger.error(f"Gemini API parse failed: {e}. Falling back to heuristics.")
        return heuristics_parse(text)

# ----------------- ANALYTICS ENGINE -----------------

def calculate_ats_score(profile: Dict[str, Any], text: str) -> Tuple[int, Dict[str, Any]]:
    """
    Calculates ATS score based on:
    - Formatting/Headings (20 pts)
    - Keyword Strength (20 pts)
    - Skills Volume (30 pts)
    - Completeness of Profile (20 pts)
    - Certifications (10 pts)
    """
    format_score = 0
    headings = ["education", "experience", "projects", "skills", "certifications"]
    text_lower = text.lower()
    for h in headings:
        if h in text_lower:
            format_score += 4
            
    # Keywords Check (Action verbs and technical attributes)
    keyword_score = 0
    action_verbs = ["developed", "built", "designed", "implemented", "managed", "optimized", "integrated", "led", "solved", "created"]
    found_verbs = [v for v in action_verbs if v in text_lower]
    keyword_score = min(20, len(found_verbs) * 2.5) # Max 20 points
    
    # Skills Check
    skills_count = len(profile.get("skills", []))
    if skills_count >= 12:
        skills_score = 30
    elif skills_count >= 8:
        skills_score = 22
    elif skills_count >= 4:
        skills_score = 15
    else:
        skills_score = 8
        
    # Completeness
    completeness_score = 0
    if profile.get("name") and profile.get("name") != "Candidate Name":
        completeness_score += 4
    if profile.get("email") and "@" in profile.get("email"):
        completeness_score += 4
    if profile.get("phone") and len(profile.get("phone")) > 7:
        completeness_score += 4
    if profile.get("education") and len(profile.get("education")) > 0:
        completeness_score += 4
    if (profile.get("experience") and len(profile.get("experience")) > 0) or (profile.get("projects") and len(profile.get("projects")) > 0):
        completeness_score += 4
        
    # Certifications
    cert_count = len(profile.get("certifications", []))
    cert_score = min(10, cert_count * 5) # 5 points per cert, max 10
    
    total_ats = int(format_score + keyword_score + skills_score + completeness_score + cert_score)
    total_ats = max(10, min(100, total_ats))
    
    breakdown = {
        "format": format_score,
        "keywords": int(keyword_score),
        "skills": skills_score,
        "completeness": completeness_score,
        "certifications": cert_score,
        "total": total_ats
    }
    
    return total_ats, breakdown

def generate_suggestions(profile: Dict[str, Any], text: str, target_career: str = None) -> List[str]:
    """Generates lists of improvements/suggestions."""
    suggestions = []
    text_lower = text.lower()
    
    # Contact Links
    if not profile.get("github") or "username" in profile.get("github").lower():
        suggestions.append("Add your GitHub Profile Link to showcase open-source projects.")
    if not profile.get("linkedin") or "username" in profile.get("linkedin").lower():
        suggestions.append("Add your LinkedIn Profile Link to connect with recruiters.")
        
    # Format and Content
    headings = ["experience", "projects", "certifications"]
    for h in headings:
        if h not in text_lower:
            suggestions.append(f"Add a dedicated '{h.capitalize()}' section to pass ATS format filters.")
            
    # Weak Project Descriptions
    projects = profile.get("projects", [])
    for proj in projects:
        if len(proj) < 60:
            suggestions.append("Expand project descriptions: Explain the technologies used and impact (e.g. 'Optimized API response time by 20%').")
            break
            
    # Certifications Check
    if len(profile.get("certifications", [])) < 2:
        suggestions.append("Add technical certifications (e.g. Coursera, AWS, or GCP) to stand out.")
        
    # Skills Check relative to Career
    if target_career and target_career in CAREER_DATA:
        req_skills = CAREER_DATA[target_career]["required_skills"]
        user_skills = [s.lower() for s in profile.get("skills", [])]
        missing_skills = [s for s in req_skills if s.lower() not in user_skills]
        for s in missing_skills[:3]:
            suggestions.append(f"Add relevant skills for your target role: learn and add '{s}' to your skills list.")
            
    # Add a fallback suggestion if everything is perfect
    if not suggestions:
        suggestions.append("Your resume structure looks strong! Focus on customizing project metrics for specific job descriptions.")
        
    return suggestions

def compute_skill_gap(user_skills: List[str], target_career: str) -> Dict[str, Any]:
    """Performs skill gap analysis comparing user skills with target career skills."""
    if target_career not in CAREER_DATA:
        return {"matching": [], "missing": [], "percentage": 0}
        
    req_skills = CAREER_DATA[target_career]["required_skills"]
    user_skills_lower = [s.lower() for s in user_skills]
    
    matching = []
    missing = []
    for skill in req_skills:
        if skill.lower() in user_skills_lower:
            matching.append(skill)
        else:
            missing.append(skill)
            
    total_req = len(req_skills)
    percentage = int((len(matching) / total_req) * 100) if total_req > 0 else 0
    
    return {
        "matching": matching,
        "missing": missing,
        "percentage": percentage
    }

def calculate_career_readiness(profile: Dict[str, Any], text: str, target_career: str) -> Dict[str, Any]:
    """Calculates Career Readiness Index based on Resume Quality, Skill Match, and Project strength."""
    ats_score, _ = calculate_ats_score(profile, text)
    
    # 1. Resume Quality (using ATS Score directly)
    resume_quality = ats_score
    
    # 2. Skill Match Score
    gap = compute_skill_gap(profile.get("skills", []), target_career)
    skill_match = gap["percentage"]
    
    # 3. Project Strength Score
    project_score = 40 # Base
    proj_text = " ".join(profile.get("projects", [])).lower()
    # Check length
    if len(proj_text) > 200:
        project_score += 20
    # Check for technical stack mentions
    tech_keywords = ["using", "framework", "database", "api", "deployed", "system", "built"]
    tech_count = sum(1 for kw in tech_keywords if kw in proj_text)
    project_score += min(20, tech_count * 4)
    # Check action verbs
    action_verbs = ["developed", "created", "designed", "implemented", "optimized"]
    verb_count = sum(1 for v in action_verbs if v in proj_text)
    project_score += min(20, verb_count * 4)
    project_score = min(100, project_score)
    
    # Combined Readiness Score
    readiness_score = int((resume_quality * 0.3) + (skill_match * 0.5) + (project_score * 0.2))
    
    return {
        "resume_quality": resume_quality,
        "skill_match": skill_match,
        "project_strength": project_score,
        "readiness_score": max(10, min(100, readiness_score))
    }

def generate_personalized_roadmap(user_skills: List[str], target_career: str) -> List[Dict[str, Any]]:
    """Builds a learning roadmap and marks which missing skills should be focused on in each phase."""
    if target_career not in CAREER_DATA:
        return []
        
    career_roadmap = CAREER_DATA[target_career]["roadmap"]
    gap = compute_skill_gap(user_skills, target_career)
    missing_skills = gap["missing"]
    
    personalized = []
    for item in career_roadmap:
        phase = item["phase"]
        title = item["title"]
        topic = item["topic"]
        
        # Determine if any missing skills map to this phase based on topic keywords
        phase_missing = []
        for ms in missing_skills:
            # Map skills to roadmap phases based on keywords
            if "phase 1" in phase.lower() or "foundations" in title.lower() or "programming" in title.lower():
                if ms in ["Python", "Java", "C++", "OOPs", "Linux", "Bash"]:
                    phase_missing.append(ms)
            elif "phase 2" in phase.lower() or "data structures" in title.lower() or "math" in title.lower() or "statistics" in title.lower():
                if ms in ["DSA", "Algorithms", "Statistics", "Probability", "NumPy", "Pandas", "Scipy"]:
                    phase_missing.append(ms)
            elif "phase 3" in phase.lower() or "databases" in title.lower() or "sql" in title.lower() or "visualization" in title.lower():
                if ms in ["SQL", "NoSQL", "MongoDB", "PostgreSQL", "MySQL", "DBMS", "Tableau", "PowerBI", "Excel", "Docker", "Containers"]:
                    phase_missing.append(ms)
            elif "phase 4" in phase.lower() or "version control" in title.lower() or "git" in title.lower() or "deep learning" in title.lower() or "orchestration" in title.lower() or "defense" in title.lower():
                if ms in ["Git", "GitHub", "PyTorch", "TensorFlow", "Deep Learning", "Kubernetes", "Terraform", "Wireshark", "Ethical Hacking", "SIEM", "Firewalls"]:
                    phase_missing.append(ms)
            elif "phase 5" in phase.lower() or "projects" in title.lower() or "deployment" in title.lower() or "monitoring" in title.lower() or "certifications" in title.lower():
                if ms in ["System Design", "CI/CD", "AWS", "Azure", "GCP", "Security Auditing", "React", "Node.js", "Express"]:
                    phase_missing.append(ms)
                    
        # Remove duplicates
        phase_missing = list(set(phase_missing))
        
        personalized.append({
            "phase": phase,
            "title": title,
            "topic": topic,
            "missing_skills_focused": phase_missing,
            "status": "Completed" if not phase_missing else "In Progress" if len(phase_missing) < 2 else "Locked"
        })
        
    return personalized

def predict_salaries(readiness_score: int, target_career: str) -> Dict[str, Any]:
    """Generates predicted fresher, mid, and senior salary ranges based on user readiness."""
    if target_career not in CAREER_DATA:
        return {"fresher": "N/A", "mid": "N/A", "predicted": "N/A"}
        
    career = CAREER_DATA[target_career]
    salaries = career["salaries"]
    
    # Extract numeric ranges from the salary string "₹4–8 LPA"
    fresher_str = salaries["Fresher"]
    match = re.findall(r"\d+", fresher_str)
    
    if len(match) == 2:
        low = int(match[0])
        high = int(match[1])
        # Linear scale predicted starting salary for fresher based on readiness (scale from low to high)
        factor = (readiness_score - 30) / 70  # Assume minimum base readiness is 30
        factor = max(0.0, min(1.0, factor))
        predicted_val = low + (high - low) * factor
        predicted_salary = f"₹{predicted_val:.1f} LPA"
    else:
        predicted_salary = fresher_str
        
    return {
        "fresher": salaries["Fresher"],
        "mid": salaries["Mid-level"],
        "senior": salaries["Senior"],
        "predicted_fresher_offer": predicted_salary
    }

# ----------------- CHATBOT ENGINE -----------------

def local_chat_response(message: str, profile: Dict[str, Any], target_career: str) -> str:
    """Smart local heuristics chatbot responder using candidate data."""
    msg = message.lower()
    name = profile.get("name", "Candidate")
    skills = profile.get("skills", [])
    certs = profile.get("certifications", [])
    
    # Get Career Gaps
    gap_skills = []
    if target_career and target_career in CAREER_DATA:
        gap = compute_skill_gap(skills, target_career)
        gap_skills = gap["missing"]
        
    if "hello" in msg or "hi " in msg or "hey" in msg:
        return f"Hello {name}! I am your AI Career Advisor. I see you are interested in **{target_career or 'selecting a career track'}**. How can I help you accelerate your career preparation today?"
        
    elif "ats" in msg or "resume score" in msg:
        text_content = f"Your current resume format and keywords are analyzed. To maximize your ATS score, ensure you have: \n1. Clear headings for 'Skills', 'Experience', and 'Projects'.\n2. Key skills like {', '.join(skills[:4])} explicitly highlighted.\n3. Action verbs like 'developed', 'designed', and 'implemented' describing your projects.\nWould you like me to suggest specific keywords?"
        
    elif "skills" in msg or "missing" in msg or "gap" in msg:
        if not target_career:
            return "Please select a career interest track on your dashboard first, so I can analyze your skill gap!"
        if not gap_skills:
            return f"Incredible work! You already possess all the required core skills for **{target_career}** according to your resume. Focus on building advanced projects!"
        return f"For a career in **{target_career}**, you have a solid foundation, but you are missing: **{', '.join(gap_skills)}**. I recommend starting with **{gap_skills[0]}** first. You can check your personalized roadmap on the dashboard for links!"
        
    elif "roadmap" in msg or "learn" in msg or "study" in msg:
        if not target_career:
            return "Choose a career track on the dashboard first, and I will outline your custom learning steps!"
        if gap_skills:
            return f"Your personalized Roadmap is structured in phases. Since you are missing **{gap_skills[0]}**, your Phase 1/2 focus should be mastering it. After that, progress to building GitHub projects containing those skills."
        return f"Since your skill match is high for **{target_career}**, focus your roadmap on Phase 4 & 5: Advanced System Architecture, Docker/Kubernetes container hosting, and Interview Preparation."
        
    elif "job" in msg or "recommend" in msg or "role" in msg:
        if not target_career:
            return "Select a career track first to see matching jobs."
        roles = [r["title"] for r in CAREER_DATA[target_career]["roles"]]
        return f"Based on your profile, I recommend targeting roles like **{', '.join(roles)}**. You have the core qualifications. Ensure you emphasize matching skills in your applications."
        
    elif "salary" in msg or "package" in msg or "lpa" in msg:
        if not target_career:
            return "Select a career interest to check salary projections."
        salaries = CAREER_DATA[target_career]["salaries"]
        return f"In the **{target_career}** domain, entry-level salaries typically range from **{salaries['Fresher']}**. With your skill set, you can aim for the higher end of this bracket by adding a couple of missing certifications."
        
    elif "certif" in msg or "course" in msg:
        if not target_career:
            return "Select a career track, and I will recommend specific certifications."
        if target_career == "AI/ML":
            return "I recommend looking into the 'TensorFlow Developer Certificate' or 'DeepLearning.AI TensorFlow/PyTorch Specializations' on Coursera."
        elif target_career == "Cloud Computing":
            return "AWS Certified Cloud Practitioner or AWS Certified Solutions Architect Associate are gold standards for your track."
        elif target_career == "Cyber Security":
            return "Start with CompTIA Security+ or Certified Ethical Hacker (CEH) to get your foot in the door."
        else:
            return "Look for certified projects on Coursera or Udemy that cover missing components in your skillset."
            
    else:
        # Generic helpful career advice
        return f"Interesting question. As your career coach, I recommend focusing on your target track of **{target_career or 'Software Engineering'}**. Let's make sure your resume highlights practical project achievements with quantitative metrics (e.g., 'improved query efficiency by 25%'). What specific technical topic would you like to discuss next?"

# Live Gemini AI Response (Alternative if API key provided)
def gemini_chat_response(message: str, profile: Dict[str, Any], target_career: str, api_key: str) -> str:
    """Uses live Gemini API to generate personalized career answers."""
    if not genai:
        return local_chat_response(message, profile, target_career)
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        system_context = f"""
        You are an expert AI Career Coach and Resume Advisor. 
        The student you are talking to has the following details extracted from their resume:
        Name: {profile.get('name')}
        Email: {profile.get('email')}
        LinkedIn: {profile.get('linkedin')}
        GitHub: {profile.get('github')}
        Skills: {', '.join(profile.get('skills', []))}
        Education: {', '.join(profile.get('education', []))}
        Experience: {', '.join(profile.get('experience', []))}
        Projects: {', '.join(profile.get('projects', []))}
        Certifications: {', '.join(profile.get('certifications', []))}
        
        Their selected target career is: {target_career or 'Software Engineering'}
        
        Respond to their question. Be professional, direct, encouraging, and highly specific to their skills and target career. Keep answers concise (under 150 words).
        """
        
        response = model.generate_content(f"{system_context}\n\nStudent Question: {message}")
        return response.text.strip()
    except Exception as e:
        logger.error(f"Gemini Chat failed: {e}. Using fallback local advisor.")
        return local_chat_response(message, profile, target_career)

# ----------------- JOB MATCH PERCENTAGE -----------------

def calculate_job_matches(user_skills: List[str], target_career: str) -> List[Dict[str, Any]]:
    """Calculates matching percentage and lists missing/matching skills for specific career roles."""
    if target_career not in CAREER_DATA:
        return []
    
    user_skills_lower = [s.lower() for s in user_skills]
    career = CAREER_DATA[target_career]
    career_reqs = career["required_skills"]
    
    # Match rate for general career skills (weight: 40%)
    general_matches = [s for s in career_reqs if s.lower() in user_skills_lower]
    general_score = len(general_matches) / len(career_reqs) if career_reqs else 0
    
    matches_list = []
    for role in career["roles"]:
        role_skills = role["skills"]
        role_matches = [s for s in role_skills if s.lower() in user_skills_lower]
        role_missing = [s for s in role_skills if s.lower() not in user_skills_lower]
        role_score = len(role_matches) / len(role_skills) if role_skills else 0
        
        # Combined score: 60% role specific, 40% general career match
        match_percent = int((role_score * 0.6 + general_score * 0.4) * 100)
        # Clamp between 30% and 98% for realistic distributions
        match_percent = max(30, min(98, match_percent))
        
        matches_list.append({
            "title": role["title"],
            "match_percentage": match_percent,
            "matching_skills": role_matches,
            "missing_skills": role_missing,
            "desc": role["desc"],
            "eligibility": role["eligibility"]
        })
        
    # Sort by match percentage descending
    return sorted(matches_list, key=lambda x: x["match_percentage"], reverse=True)

# ----------------- AI MOCK INTERVIEW -----------------

INTERVIEW_QUESTIONS = {
    "Software Developer": [
        "What is Object-Oriented Programming (OOP) and what are its four core principles?",
        "Explain the difference between a stack and a queue data structure, and give a real-world use case for each.",
        "How do you design a relational database schema for an e-commerce cart, and what are foreign keys used for?"
    ],
    "Python Developer": [
        "What are Python list comprehensions and generators, and when would you prefer a generator?",
        "Explain the difference between local, global, and non-local variables in Python scopes.",
        "How does memory management work in Python? Mention garbage collection and reference counting."
    ],
    "Backend Engineer": [
        "What are microservices, and how do they differ from monolithic architectures?",
        "Explain database normalization (1NF, 2NF, 3NF) and when you might intentionally denormalize a database.",
        "How do secure JWT (JSON Web Token) authentication mechanisms protect API endpoints?"
    ],
    "AI Engineer": [
        "Explain the difference between supervised and unsupervised learning, and name two algorithms for each.",
        "What is overfitting in neural networks, and what techniques can you use to prevent it?",
        "How do activation functions like ReLU and Sigmoid work, and why are they necessary in deep learning models?"
    ],
    "Machine Learning Engineer": [
        "What is the bias-variance tradeoff, and how does it relate to model complexity?",
        "How do precision, recall, and F1-score evaluate class imbalanced datasets?",
        "Describe the gradient descent optimization algorithm and how learning rate impacts training convergence."
    ],
    "Data Scientist": [
        "What is exploratory data analysis (EDA) and why is it crucial in a data science project?",
        "Explain the difference between correlation and causation with a simple example.",
        "What is a random forest model, and how does it combine multiple decision trees?"
    ],
    "Data Analyst": [
        "What is the difference between SQL GROUP BY and ORDER BY clauses, and how do window functions work?",
        "How do you handle missing values or outliers in a dataset before creating visualizations?",
        "Describe a time you used Tableau or PowerBI to present data insights to non-technical business managers."
    ],
    "Frontend Developer": [
        "What is the DOM, and how does React's Virtual DOM improve application rendering performance?",
        "Explain CSS Flexbox and Grid, and when you would choose one over the other.",
        "What are React Hooks, and how do useEffect and useState manage component states?"
    ],
    "Cyber Security Analyst": [
        "What is the OSI model, and at which layer do routers and firewalls typically operate?",
        "Describe the difference between symmetric and asymmetric cryptography, and where SSL/TLS uses them.",
        "What is a SQL injection vulnerability, and how can backend developers prevent it?"
    ],
    "Penetration Tester": [
        "What is the difference between active and passive reconnaissance in a penetration test?",
        "How does Wireshark analyze packet captures, and what indicators point to a potential man-in-the-middle attack?",
        "Explain cross-site scripting (XSS) and the difference between stored and reflected XSS."
    ],
    "Cloud Engineer": [
        "What is Infrastructure as Code (IaC), and what are the benefits of using tools like Terraform?",
        "Explain the difference between a container (Docker) and a Virtual Machine (VM).",
        "How do Load Balancers and Auto Scaling Groups maintain high availability in AWS or Azure clouds?"
    ],
    "DevOps Engineer": [
        "What is CI/CD, and how do pipelines automate testing, building, and hosting?",
        "Explain Kubernetes pods, services, and deployments, and how they orchestrate Docker containers.",
        "How do you implement centralized logging and monitoring (e.g. Prometheus, Grafana, ELK stack) in microservices?"
    ]
}

DEFAULT_QUESTIONS = [
    "Tell me about a challenging technical project you worked on and how you resolved the obstacles.",
    "How do you keep your technical skills updated with fast-moving industry frameworks?",
    "Explain the difference between Git merge and Git rebase, and how they manage branch histories."
]

def get_interview_questions(role: str) -> List[str]:
    """Retrieves 3 standard technical/behavioral interview questions for a selected role."""
    return INTERVIEW_QUESTIONS.get(role, DEFAULT_QUESTIONS)

QUESTION_KEYWORDS = {
    "Object-Oriented Programming": ["class", "object", "inheritance", "polymorphism", "encapsulation", "abstraction"],
    "stack and a queue": ["lifo", "fifo", "push", "pop", "enqueue", "dequeue", "stack", "queue"],
    "relational database schema": ["foreign key", "primary key", "relation", "table", "schema", "join", "normalized"],
    "list comprehensions and generators": ["comprehension", "generator", "yield", "memory", "lazy", "iterator"],
    "local, global, and non-local": ["scope", "variable", "global", "nonlocal", "local", "nested"],
    "memory management work in Python": ["garbage collection", "reference count", "memory", "allocat", "cycle"],
    "microservices": ["microservice", "monolith", "decouple", "api", "independent", "scalable"],
    "database normalization": ["normal", "1nf", "2nf", "3nf", "redundancy", "anomaly", "dependency"],
    "secure JWT": ["jwt", "token", "signature", "payload", "secret", "verify", "bearer"],
    "supervised and unsupervised": ["label", "unsupervised", "supervised", "classify", "cluster", "regression"],
    "overfitting in neural networks": ["overfit", "dropout", "regularization", "validation", "early stop", "epochs"],
    "activation functions": ["relu", "sigmoid", "activation", "non-linear", "gradient", "weight"],
    "bias-variance tradeoff": ["bias", "variance", "overfit", "underfit", "complexity", "noise"],
    "precision, recall": ["precision", "recall", "f1", "confusion matrix", "imbalance", "threshold"],
    "gradient descent": ["gradient descent", "learning rate", "optimizer", "loss", "convergence", "minima"],
    "exploratory data analysis": ["eda", "clean", "outlier", "distribution", "missing", "visual"],
    "correlation and causation": ["correlation", "causation", "independent", "relation", "cause"],
    "random forest": ["random forest", "decision tree", "ensemble", "bagging", "bootstrap"],
    "SQL GROUP BY": ["group by", "order by", "window", "partition", "rank", "aggregate"],
    "Tableau or PowerBI": ["dashboard", "tableau", "powerbi", "visual", "report", "kpi"],
    "Virtual DOM": ["virtual dom", "dom", "diff", "reconciliation", "render", "update"],
    "CSS Flexbox": ["flex", "grid", "layout", "dimension", "align", "container"],
    "React Hooks": ["hook", "usestate", "useeffect", "state", "lifecycle", "render"],
    "OSI model": ["osi", "layer", "ip", "tcp", "packet", "routing", "firewall"],
    "symmetric and asymmetric": ["symmetric", "asymmetric", "private key", "public key", "encrypt", "ssl", "tls"],
    "SQL injection": ["sql injection", "parameter", "sanitize", "input", "query", "prepared"],
    "active and passive": ["reconnaissance", "active", "passive", "nmap", "whois", "scan"],
    "Wireshark": ["wireshark", "packet", "capture", "mitm", "arp", "handshake"],
    "cross-site scripting": ["xss", "cross-site scripting", "stored", "reflected", "dom", "script", "inject"],
    "Infrastructure as Code": ["iac", "terraform", "infrastructure", "automate", "version control", "state"],
    "Docker": ["docker", "container", "vm", "hypervisor", "image", "kernel", "virtual machine"],
    "Load Balancers": ["load balancer", "auto scaling", "aws", "redundant", "instance", "availab"],
    "CI/CD": ["ci/cd", "pipeline", "jenkins", "git", "deploy", "build", "test"],
    "Kubernetes": ["kubernetes", "pod", "deployment", "service", "orchestrat", "cluster"],
    "monitoring": ["prometheus", "grafana", "monitor", "log", "metrics", "alert"]
}

def evaluate_interview_answers(role: str, questions: List[str], answers: List[str]) -> Dict[str, Any]:
    """NLP-based interview answers evaluator scoring Technical, Communication, and Confidence."""
    # Ensure we have 3 answers
    while len(answers) < 3:
        answers.append("")
        
    scores_tech = []
    scores_comm = []
    scores_conf = []
    suggestions = []
    
    filler_words = ["uh", "um", "like", "actually", "basically", "so yeah", "you know"]
    
    for idx, (question, answer) in enumerate(zip(questions, answers)):
        ans_lower = answer.lower()
        ans_len = len(ans_lower)
        
        # 1. Technical Evaluation (Keywords)
        matched_kw = 0
        target_keywords = []
        # Find matching question keywords based on words in the question
        for q_key, kws in QUESTION_KEYWORDS.items():
            if q_key.lower() in question.lower():
                target_keywords = kws
                break
                
        if not target_keywords:
            target_keywords = ["project", "challenge", "code", "learn", "git", "experience", "use", "solve"]
            
        for kw in target_keywords:
            if kw in ans_lower:
                matched_kw += 1
                
        kw_rate = (matched_kw / len(target_keywords)) if target_keywords else 0
        tech_score = int(40 + (kw_rate * 60)) # Base 40, up to 100
        if ans_len < 15:
            tech_score = max(10, tech_score - 30) # Heavy penalty for empty/tiny answer
        scores_tech.append(tech_score)
        
        # 2. Communication Evaluation (length and verb structures)
        comm_score = 40
        if ans_len > 250:
            comm_score = 95
        elif ans_len > 120:
            comm_score = 80
        elif ans_len > 50:
            comm_score = 65
        elif ans_len > 15:
            comm_score = 50
            
        # Action verbs count
        verbs = ["use", "built", "design", "manage", "crea", "implement", "develop", "code", "work"]
        verb_matches = sum(1 for v in verbs if v in ans_lower)
        comm_score = min(100, comm_score + (verb_matches * 3))
        scores_comm.append(comm_score)
        
        # 3. Confidence Evaluation (filler words)
        fillers_found = 0
        for f in filler_words:
            fillers_found += ans_lower.count(f)
            
        conf_score = max(40, 100 - (fillers_found * 8))
        if ans_len < 15:
            conf_score = max(10, conf_score - 30)
        scores_conf.append(conf_score)
        
        # Generate suggestions per question if score is low
        if tech_score < 70 and ans_len > 15:
            suggestions.append(f"Q{idx+1} Suggestion: Include more technical terms. For example, explain: {', '.join(target_keywords[:3])}.")
        if fillers_found > 2:
            suggestions.append(f"Q{idx+1} Suggestion: Try to minimize pause words like 'um', 'uh', and 'like' to sound more professional.")
            
    avg_tech = int(sum(scores_tech) / 3)
    avg_comm = int(sum(scores_comm) / 3)
    avg_conf = int(sum(scores_conf) / 3)
    
    overall = int((avg_tech * 0.5) + (avg_comm * 0.3) + (avg_conf * 0.2))
    
    if avg_tech < 60:
        suggestions.append("Technical Suggestion: Refresh core concepts for the role and practice coding basics before your next attempt.")
    if avg_comm < 70:
        suggestions.append("Communication Suggestion: Elaborate more in your answers. Provide specific project context (e.g. 'STAR' method: Situation, Task, Action, Result).")
        
    if not suggestions:
        suggestions.append("Outstanding work! Your technical knowledge is solid, and your communication is clean. Ready for real interviews!")
        
    return {
        "technical_score": avg_tech,
        "communication_score": avg_comm,
        "confidence_score": avg_conf,
        "overall_score": overall,
        "suggestions": suggestions
    }

# ----------------- AUTOMATED CSV DATABASE LOGGING -----------------

import csv
import datetime
import os

CSV_FILE_PATH = "user_records.csv"

def sync_user_to_csv(username: str, email: str, target_career: str, ats_score: int, readiness_score: int, skills: List[str], gap_data: dict, interview_data: dict = None) -> None:
    """Logs user profile metrics, skills counts, and mock interview results to a persistent CSV file."""
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Prepare row data strings
        matching_skills_str = ", ".join(gap_data.get("matching", []))
        missing_skills_str = ", ".join(gap_data.get("missing", []))
        
        interview_role = ""
        interview_score_str = ""
        if interview_data:
            interview_role = interview_data.get("role", "")
            interview_score_str = str(interview_data.get("overall_score", ""))
            
        row_data = {
            "Username": username,
            "Email": email,
            "TargetCareer": target_career or "",
            "ATSScore": str(ats_score) if ats_score is not None else "",
            "CareerReadiness": str(readiness_score) if readiness_score is not None else "",
            "SkillsCount": str(len(skills)),
            "MatchingSkills": matching_skills_str,
            "MissingSkills": missing_skills_str,
            "MockInterviewRole": interview_role,
            "MockInterviewScore": interview_score_str,
            "Timestamp": timestamp
        }
        
        headers = ["Username", "Email", "TargetCareer", "ATSScore", "CareerReadiness", "SkillsCount", "MatchingSkills", "MissingSkills", "MockInterviewRole", "MockInterviewScore", "Timestamp"]
        
        rows = []
        updated = False
        if os.path.exists(CSV_FILE_PATH):
            with open(CSV_FILE_PATH, mode='r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for r in reader:
                    if r["Username"] == username:
                        # Update existing record
                        for key in headers:
                            if key in row_data and row_data[key]:
                                r[key] = row_data[key]
                            elif key == "Timestamp":
                                r[key] = timestamp
                        updated = True
                    rows.append(r)
                    
        if not updated:
            rows.append(row_data)
            
        # Write back to CSV
        with open(CSV_FILE_PATH, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
            
        logger.info(f"Successfully synced user {username} to CSV.")
    except Exception as e:
        logger.error(f"Error syncing user to CSV: {e}")

