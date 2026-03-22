"""
Extracts structured information from raw resume text.

Extracts:
  - Name    : Multi-heuristic detection
  - Email   : Regex
  - Phone   : Regex
  - Skills  : Keyword matching against a curated tech skills list
  - Education  : Section keyword matching
  - Experience : Section keyword matching
  - Projects   : Section keyword matching
"""
import re
import logging

logger = logging.getLogger(__name__)

# ── Comprehensive skills list ─────────────────────────────────────────────────
KNOWN_SKILLS = [
    # Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "c", "go",
    "rust", "kotlin", "swift", "ruby", "php", "scala", "r", "matlab",
    "bash", "shell", "perl", "dart", "flutter",

    # Web Frontend
    "html", "css", "sass", "less", "react", "angular", "vue", "nextjs",
    "nuxtjs", "svelte", "jquery", "bootstrap", "tailwind", "webpack",
    "vite", "redux", "graphql",

    # Web Backend
    "nodejs", "express", "django", "flask", "fastapi", "spring", "spring boot",
    "asp.net", "laravel", "rails", "rest api", "soap", "websocket",

    # Data & ML & AI
    "machine learning", "deep learning", "nlp", "computer vision",
    "data science", "data analysis", "data engineering",
    "tensorflow", "pytorch", "keras", "scikit-learn", "xgboost",
    "pandas", "numpy", "matplotlib", "seaborn", "plotly",
    "huggingface", "langchain", "openai", "llm", "rag",
    "transformers", "bert", "gpt", "stable diffusion",
    "opencv", "nltk", "spacy",

    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "heroku", "vercel", "netlify",
    "docker", "kubernetes", "terraform", "ansible", "puppet", "chef",
    "jenkins", "github actions", "gitlab ci", "circleci",
    "ci/cd", "linux", "unix", "nginx", "apache",

    # Databases
    "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
    "sqlite", "dynamodb", "firebase", "cassandra", "neo4j",
    "oracle", "sql server", "mariadb", "supabase",

    # Tools & Platforms
    "git", "github", "gitlab", "bitbucket", "jira", "confluence",
    "postman", "swagger", "figma", "adobe xd", "tableau",
    "power bi", "excel", "spark", "hadoop", "kafka", "airflow",
    "celery", "rabbitmq", "grafana", "prometheus",

    # Mobile
    "android", "ios", "react native", "flutter", "xamarin",

    # Security
    "cybersecurity", "penetration testing", "ethical hacking",
    "oauth", "jwt", "ssl", "tls",

    # Soft skills
    "leadership", "communication", "teamwork", "problem solving",
    "agile", "scrum", "kanban", "project management", "mentoring",
    "critical thinking", "time management"
]

# Section header keywords
EDUCATION_KEYWORDS = [
    "education", "academic background", "academic qualification",
    "university", "college", "degree", "qualification",
    "bachelor", "master", "phd", "b.tech", "m.tech",
    "b.sc", "m.sc", "b.e", "m.e", "mba", "schooling"
]

EXPERIENCE_KEYWORDS = [
    "experience", "work experience", "professional experience",
    "employment", "work history", "career history",
    "internship", "job", "position", "role", "company",
    "organization", "employer"
]

PROJECT_KEYWORDS = [
    "project", "projects", "personal projects",
    "academic projects", "portfolio", "open source"
]

SUMMARY_KEYWORDS = [
    "summary", "objective", "profile", "about me",
    "professional summary", "career objective", "overview"
]


def extract_info(text: str) -> dict:
    """
    Extract structured fields from raw resume text.

    Args:
        text: Cleaned resume text

    Returns:
        Dict with name, email, phone, skills, education, experience, projects
    """
    return {
        "name":       _extract_name(text),
        "email":      _extract_email(text),
        "phone":      _extract_phone(text),
        "skills":     _extract_skills(text),
        "education":  _extract_section(text, EDUCATION_KEYWORDS, max_lines=6),
        "experience": _extract_section(text, EXPERIENCE_KEYWORDS, max_lines=8),
        "projects":   _extract_section(text, PROJECT_KEYWORDS, max_lines=6),
    }


def _extract_name(text: str) -> str:
    """
    Multi-strategy name extraction:
    1. Look for 'Name:' label
    2. First short alphabetic line (heuristic)
    3. Line before email
    """
    # Strategy 1: explicit label
    match = re.search(r'(?:name\s*[:\-]\s*)([A-Za-z\s\.]+)', text, re.IGNORECASE)
    if match:
        name = match.group(1).strip()
        if 2 < len(name) < 50:
            return name

    lines = [l.strip() for l in text.split("\n") if l.strip()]

    # Strategy 2: first short alphabetic line in top 8 lines
    for line in lines[:8]:
        # Remove common non-name patterns
        if any(kw in line.lower() for kw in
               ["resume", "curriculum", "cv", "email", "phone", "address",
                "linkedin", "github", "http", "@", "objective", "summary"]):
            continue
        # Must look like a name: 2-5 words, mostly letters
        words = line.split()
        if (2 <= len(words) <= 5
                and re.match(r'^[A-Za-z\s\.\-]+$', line)
                and len(line) > 4
                and len(line) < 50):
            return line

    # Strategy 3: line immediately before email
    email = _extract_email(text)
    if email != "Not found":
        for i, line in enumerate(lines):
            if email in line and i > 0:
                prev = lines[i - 1].strip()
                if re.match(r'^[A-Za-z\s\.]+$', prev) and len(prev) > 3:
                    return prev

    return "Not found"


def _extract_email(text: str) -> str:
    """Extract first email address via regex."""
    match = re.search(r'[\w\.\+\-]+@[\w\.\-]+\.[a-zA-Z]{2,}', text)
    return match.group(0) if match else "Not found"


def _extract_phone(text: str) -> str:
    """
    Extract phone number using multiple patterns.
    Handles: +91-XXXXXXXXXX, (XXX) XXX-XXXX, 10-digit numbers, etc.
    """
    patterns = [
        r'\+?\d{1,3}[\s\-\.]?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}',  # International
        r'\+?\d{1,3}[\s\-]?\d{5}[\s\-]?\d{5}',                           # +91 XXXXX XXXXX
        r'\b\d{10}\b',                                                      # Plain 10-digit
        r'\(\d{3}\)\s*\d{3}[\s\-]\d{4}',                                  # (XXX) XXX-XXXX
        r'\b\d{3}[\-\.]\d{3}[\-\.]\d{4}\b',                               # XXX-XXX-XXXX
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            phone = match.group(0).strip()
            digits = re.sub(r'\D', '', phone)
            if len(digits) >= 10:
                return phone
    return "Not found"


def _extract_skills(text: str) -> list[str]:
    """
    Match resume text against known skills list.
    Uses word boundary matching to avoid false positives (e.g. 'C' in 'Calculate').
    """
    found = []
    text_lower = text.lower()

    for skill in KNOWN_SKILLS:
        skill_lower = skill.lower()
        # Use word boundary for single short words, substring for phrases
        if len(skill_lower.split()) > 1:
            if skill_lower in text_lower:
                found.append(skill)
        else:
            # Word boundary check for single words
            pattern = r'\b' + re.escape(skill_lower) + r'\b'
            if re.search(pattern, text_lower):
                found.append(skill)

    return list(dict.fromkeys(found))  # Deduplicate preserving order


def _extract_section(text: str, keywords: list[str],
                     max_lines: int = 6) -> list[str]:
    """
    Extract content lines from a resume section identified by header keywords.

    Improved logic:
    - Finds the section header line
    - Collects meaningful content lines after it
    - Stops at the next section header
    - Returns fallback if section not found
    """
    lines = text.split("\n")
    section_lines = []
    in_section = False
    all_section_keywords = (
        EDUCATION_KEYWORDS + EXPERIENCE_KEYWORDS +
        PROJECT_KEYWORDS + SUMMARY_KEYWORDS +
        ["skills", "achievements", "certifications",
         "awards", "publications", "languages",
         "hobbies", "interests", "references"]
    )

    for line in lines:
        stripped = line.strip()
        stripped_lower = stripped.lower()

        # Detect section start
        if not in_section:
            if any(kw == stripped_lower or stripped_lower.startswith(kw)
                   for kw in keywords):
                in_section = True
                continue

        elif in_section:
            # Detect next section header → stop
            is_new_header = (
                stripped
                and len(stripped) < 50
                and any(kw in stripped_lower for kw in all_section_keywords)
                and not any(kw in stripped_lower for kw in keywords)
            )
            if is_new_header and section_lines:
                break

            # Add meaningful content lines (skip very short or empty)
            if stripped and len(stripped) > 8:
                # Clean bullet points and dashes
                clean = re.sub(r'^[\•\-\*\>\·\◦\▪\●]\s*', '', stripped)
                if clean:
                    section_lines.append(clean)

            if len(section_lines) >= max_lines:
                break

    return section_lines if section_lines else ["Not detected in resume"]
