[# AI Resume Analyzer](https://ai-resume-analyzer-bszdipqghrumvahde9t5yr.streamlit.app/)

A local, explainable resume-to-job matching application for a student portfolio. It uses natural language processing, TF-IDF, cosine similarity, configurable skill matching, Streamlit and SQLite. No API key, cloud AI, or trained model download is required.

<img width="1912" height="862" alt="Screenshot 2026-12-19 192959" src="https://github.com/user-attachments/assets/ac2bcbb8-0a4b-4c51-9c89-c00f6622366a" />
<img width="1916" height="857" alt="Screenshot 2026-12-19 192922" src="https://github.com/user-attachments/assets/40d8442a-71e6-4fba-a361-f4d538895e34" />



## Dynamic interface

The dashboard now includes a violet gradient header, teal and amber skill tags, a colored score gauge, interactive Plotly charts, searchable skill filters, tabbed results, and a score-history trend chart. Changing inputs after an analysis displays a reminder to rerun it.


## Features

- PDF, DOCX, and UTF-8 TXT resume parsing
- Job description comparison and an estimated match score
- Technical and professional skill detection, including aliases
- Matched and missing job keywords, resume-section checklist, contact-field hints
- Interactive Plotly chart and personalized improvement suggestions
- Optional local, score-only SQLite history and CSV export
- Plain-text report export, sample inputs and automated tests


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


## Limitations and privacy

This is a portfolio prototype, not a commercial ATS, hiring prediction, or candidate screening tool. Scores are heuristic and are not calibrated against employer decisions. Exact keyword matching does not establish actual skill proficiency or understand all synonyms, negation, or required versus preferred qualifications. TF-IDF can reward repeated terms and miss semantic relationships. Scanned/image-only PDFs are not supported; complex resume layouts can lose text ordering. Contact and section detection are approximate. Do not invent skills or achievements to increase a score.

