"""Local, explainable resume analysis. No external AI service is used."""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Canonical skills and their common aliases. Extend for other job roles.
SKILLS = {
    'Python': ['python'], 'Java': ['java'], 'JavaScript': ['javascript', 'js'],
    'TypeScript': ['typescript'], 'C': ['c'], 'C++': ['c++'], 'C#': ['c#', 'c sharp'],
    'HTML': ['html', 'html5'], 'CSS': ['css', 'css3'], 'SQL': ['sql'],
    'MySQL': ['mysql'], 'PostgreSQL': ['postgresql', 'postgres'], 'MongoDB': ['mongodb'],
    'SQLite': ['sqlite'], 'React': ['react', 'react.js', 'reactjs'], 'Angular': ['angular'],
    'Node.js': ['node.js', 'nodejs'], 'Express': ['express.js', 'expressjs'],
    'Flask': ['flask'], 'Django': ['django'], 'FastAPI': ['fastapi'],
    'Spring Boot': ['spring boot'], 'REST APIs': ['rest api', 'rest apis', 'restful api', 'restful apis'],
    'Git': ['git'], 'GitHub': ['github'], 'Linux': ['linux'], 'Docker': ['docker'],
    'Kubernetes': ['kubernetes', 'k8s'], 'AWS': ['aws', 'amazon web services'],
    'Azure': ['azure', 'microsoft azure'], 'CI/CD': ['ci/cd', 'continuous integration'],
    'Machine Learning': ['machine learning', 'ml'], 'Deep Learning': ['deep learning'],
    'NLP': ['nlp', 'natural language processing'], 'Scikit-learn': ['scikit-learn', 'sklearn'],
    'TensorFlow': ['tensorflow'], 'PyTorch': ['pytorch'], 'Pandas': ['pandas'],
    'NumPy': ['numpy'], 'Data Analysis': ['data analysis', 'data analytics'],
    'Power BI': ['power bi'], 'Tableau': ['tableau'], 'Excel': ['excel', 'ms excel'],
    'Data Structures': ['data structures', 'dsa'], 'Algorithms': ['algorithms', 'dsa'],
    'Object-Oriented Programming': ['oop', 'object oriented programming', 'object-oriented programming'],
    'Software Testing': ['software testing', 'unit testing'], 'Selenium': ['selenium'],
    'Agile': ['agile', 'scrum'], 'Communication': ['communication', 'communication skills'],
    'Teamwork': ['teamwork', 'collaboration'], 'Problem Solving': ['problem solving', 'problem-solving'],
    'Customer Service': ['customer service', 'customer support'],
}
SECTIONS = {
    'Summary': ['summary', 'profile', 'professional summary', 'career objective', 'objective', 'about me'],
    'Education': ['education', 'academic qualifications', 'academic background'],
    'Skills': ['skills', 'technical skills', 'core competencies', 'technologies'],
    'Experience': ['experience', 'work experience', 'professional experience', 'employment', 'internships'],
    'Projects': ['projects', 'academic projects', 'personal projects', 'project experience'],
    'Certifications': ['certifications', 'certificates', 'training and certifications'],
}
EMAIL_RE = re.compile(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}')
PHONE_RE = re.compile(r'(?<!\w)(?:\+\d{1,3}[ -]?)?(?:\(?\d{3,5}\)?[ -]?){2,4}(?!\w)')


def extract_skills(text):
    # Prevent Java/JavaScript and C/C++ false substring matches.
    found = set()
    for skill, aliases in SKILLS.items():
        for alias in aliases:
            pattern = r'(?<![\w+#])' + re.escape(alias) + r'(?![\w+#])'
            if re.search(pattern, text, re.IGNORECASE):
                found.add(skill)
                break
    return found


def contact_details(text):
    email = EMAIL_RE.search(text)
    phone = next((m.group().strip() for m in PHONE_RE.finditer(text)
                  if 10 <= len(re.sub(r'\D', '', m.group())) <= 15), None)
    first = next((line.strip() for line in text.splitlines() if line.strip()), '')
    # Resume layouts vary; show this only as a possible name.
    name = first if 2 <= len(first.split()) <= 5 and re.fullmatch(r"[\w .’'-]+", first) \
        and not any(c.isdigit() for c in first) \
        and not re.search(r'\b(resume|curriculum|developer|engineer|student|analyst|profile)\b', first, re.I) else None
    return {'possible_name': name, 'email': email.group() if email else None, 'phone': phone}


def detect_sections(text):
    result = {}
    for section, headings in SECTIONS.items():
        aliases = '|'.join(re.escape(h) for h in headings)
        result[section] = bool(re.search(r'^\s*(?:' + aliases + r')\s*(?::[^\n]*|[-–—]\s*)?$', text, re.I | re.M))
    return result


def text_similarity(resume, job):
    # Remove emails so identifying details do not affect text matching.
    documents = [EMAIL_RE.sub(' ', s) for s in (resume, job)]
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2), sublinear_tf=True)
    try:
        matrix = vectorizer.fit_transform(documents)
    except ValueError:  # e.g. only stop words
        return 0.0
    return float(cosine_similarity(matrix[0:1], matrix[1:2])[0, 0])


def analyze_resume(resume, job):
    if not resume.strip() or not job.strip():
        raise ValueError('Both resume text and job description are required.')
    resume_skills, job_skills = extract_skills(resume), extract_skills(job)
    matched = resume_skills & job_skills
    missing = job_skills - resume_skills
    coverage = 100 * len(matched) / len(job_skills) if job_skills else None
    similarity = 100 * text_similarity(resume, job)
    score = 0.7 * coverage + 0.3 * similarity if coverage is not None else similarity
    sections = detect_sections(resume)
    contact = contact_details(resume)
    suggestions = []
    if missing:
        suggestions.append('Review these job keywords not detected in your resume: ' + ', '.join(sorted(missing)) + '. Include them only if you genuinely have the skills.')
    if not job_skills:
        suggestions.append('No listed skills were recognized in the job description. The match score uses text similarity alone; review requirements manually.')
    if not contact['email']:
        suggestions.append('Add a professional contact email.')
    if not contact['phone']:
        suggestions.append('Check that your contact number is present and readable.')
    for section in ('Education', 'Skills'):
        if not sections[section]:
            suggestions.append(f'Consider adding a clearly labeled {section} section, if applicable.')
    if not sections['Projects'] and not sections['Experience']:
        suggestions.append('Include relevant academic projects, internships or work experience.')
    if not re.search(r'\b\d+(?:\.\d+)?\s*(?:%|users|seconds|hours|days|records|requests)\b|\d+%', resume, re.I):
        suggestions.append('Where you have evidence, describe project outcomes with measurable results.')
    suggestions.append('Use clear headings and tailor your bullet points to the role without exaggerating qualifications.')
    return {
        'score': round(min(100, max(0, score)), 1),
        'skill_coverage': None if coverage is None else round(coverage, 1),
        'text_similarity': round(similarity, 1),
        'matched_skills': sorted(matched), 'missing_skills': sorted(missing),
        'resume_skills': sorted(resume_skills), 'job_skills': sorted(job_skills),
        'sections': sections, 'contact': contact, 'word_count': len(resume.split()),
        'suggestions': suggestions,
    }
