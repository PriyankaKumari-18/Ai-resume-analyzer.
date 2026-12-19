# AI Resume Analyzer

A local, explainable resume-to-job matching application for a student portfolio. It uses natural language processing, TF-IDF, cosine similarity, configurable skill matching, Streamlit and SQLite. No API key, cloud AI, or trained model download is required.

## Version 2: Dynamic interface

The dashboard now includes a violet gradient header, teal and amber skill tags, a colored score gauge, interactive Plotly charts, searchable skill filters, tabbed results, and a score-history trend chart. Changing inputs after an analysis displays a reminder to rerun it.

### Upgrade an existing installation (Windows)

Stop the running Streamlit server with **Ctrl+C**. Copy the new `app.py` and `.streamlit/config.toml` from this archive into the corresponding locations of your existing project (the folder containing your original `app.py`). Replace both existing files when prompted. Your virtual environment, original analysis engine and local history database can remain unchanged.

From your existing project terminal, with the virtual environment active, run:

```powershell
python -m streamlit run app.py
```

No additional dependencies are required. If you install from scratch, follow the instructions below.

## Features

- PDF, DOCX, and UTF-8 TXT resume parsing
- Job description comparison and an estimated match score
- Technical and professional skill detection, including aliases
- Matched and missing job keywords, resume-section checklist, contact-field hints
- Interactive Plotly chart and personalized improvement suggestions
- Optional local, score-only SQLite history and CSV export
- Plain-text report export, sample inputs and automated tests

## Run in VS Code (Windows)

1. Install Python 3.11 or 3.12 and Visual Studio Code. During Python installation, enable **Add Python to PATH**.
2. Unzip the project, open VS Code, choose **File > Open Folder**, and select the `resume-analyzer` folder (the folder containing `app.py`).
3. Open **Terminal > New Terminal**. Run these commands one at a time in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If you installed Python 3.11, use `py -3.11` instead of `py -3.12`. If `py` is unavailable, try `python -m venv .venv`. The commands directly call the virtual environment Python executable, so no change to PowerShell execution policy is needed.

4. Open the local URL displayed in your terminal (usually `http://localhost:8501`).
5. Turn on **Use sample resume and job description** in Settings, then click **Analyze resume** to try the demo. Turn the setting off to upload your own resume.
6. Press `Ctrl+C` in the terminal to stop the application.

## Run on macOS/Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

## Project files

```text
resume-analyzer/
├── app.py                     # Streamlit interface and chart
├── analyzer.py                # NLP, scoring, regex and recommendations
├── parser.py                  # PDF/DOCX/TXT text extraction
├── database.py                # Local SQLite history
├── report.py                  # Text report generation
├── requirements.txt          # Python package dependencies
├── README.md                  # Setup and design explanation
├── .gitignore                 # Protect local data and exclude generated files
├── .streamlit/config.toml      # Dashboard theme and upload limit
├── samples/
│   ├── sample_resume.txt
│   └── job_description.txt
└── tests/
    └── test_analyzer.py
```

`history.db` is generated automatically when the history tab runs. It is excluded from Git.

## How the NLP works

1. Parse the resume into plain text. Normalize common skill aliases (e.g., sklearn → Scikit-learn).
2. Detect job and resume skills from the configurable dictionary in `analyzer.py`. Intersect the sets for matched skills and subtract the resume skills from job skills to find missing mentions.
3. Convert both text documents to TF-IDF feature vectors using single words and two-word phrases. Stop words are excluded.
4. Calculate cosine similarity between the two vectors, which measures their overlap independently of their vector length.
5. Calculate skill coverage: `matched job skills / recognized job skills × 100`.
6. Combine the two metrics:

   `Estimated score = 0.70 × skill coverage + 0.30 × text similarity percentage`

   If no job skills are recognized, report text similarity alone and explicitly show skill coverage as unavailable.
7. Detect common headings and contact fields, and produce suggestions based on observed omissions. The final score does not use the name or email as a scoring feature (emails are removed from TF-IDF input).

Example: when 6 out of 8 detected skills match and text similarity is 40%, the score is `0.70 × 75 + 0.30 × 40 = 64.5%`.

## Run tests (Windows)

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On macOS/Linux replace the executable prefix with `.venv/bin/python`.

The included tests cover skill boundaries and aliases, score calculations, identical text, empty input, file parsing, report export, and SQLite history. All six tests passed during development. The Streamlit/Plotly interface was syntax-checked, but it was not launched in the development environment because those packages were unavailable.

## Upload to GitHub

Create an empty repository named `ai-resume-analyzer` in your GitHub account. From the project folder, use:

```bash
git init
git add .
git commit -m "Build AI resume analyzer with NLP"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-resume-analyzer.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username. Do not commit your personal resumes, job applications containing private details, virtual environment, credentials or database. The provided samples are fictional.

## Resume description (after you run and understand the project)

**AI Resume Analyzer | Python, Streamlit, scikit-learn, NLP, SQLite**

- Developed a resume analysis application to extract text from PDF, DOCX and TXT files and compare resumes against target job descriptions.
- Implemented TF-IDF and cosine similarity with configurable skill matching to calculate an explainable relevance score and identify missing skill mentions.
- Built an interactive dashboard with Plotly visualizations, recommendation generation, report exports and optional SQLite analysis history.

## Interview explanation

"I built a resume analysis tool that compares a resume against a job description. It uses text extraction, regular expressions, TF-IDF and cosine similarity. I combine text similarity and job skill coverage to produce an explainable score, along with recommendations. Streamlit provides the interface, while SQLite stores optional score history."

- **Why TF-IDF?** It converts text into numerical features based on terms and their relative importance.
- **Why cosine similarity?** It compares the directions of document vectors and measures lexical overlap.
- **Why SQLite?** It gives this local prototype a simple embedded relational database without running a separate server.
- **Why not use an LLM?** Local NLP is inexpensive, explainable, and doesn't require transmitting resumes to an external API.

## Limitations and privacy

This is a portfolio prototype, not a commercial ATS, hiring prediction, or candidate screening tool. Scores are heuristic and are not calibrated against employer decisions. Exact keyword matching does not establish actual skill proficiency or understand all synonyms, negation, or required versus preferred qualifications. TF-IDF can reward repeated terms and miss semantic relationships. Scanned/image-only PDFs are not supported; complex resume layouts can lose text ordering. Contact and section detection are approximate. Do not invent skills or achievements to increase a score.

Run it on your own computer to keep uploads local. Only optional scores, counts and timestamps are persisted; no resume text or contact details are stored in history. The interface is intended for single-user local use. A public deployment would need separate user authentication, isolation, rate limits, and stronger handling of untrusted documents. The local database is not encrypted. Do not use it to make hiring decisions.
