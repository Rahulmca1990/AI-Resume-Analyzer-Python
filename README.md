# AI Resume Analyzer (Python Tkinter + NLP)

A free, local desktop app that compares a resume to a job description using TF-IDF and cosine similarity, identifies matching and missing keywords, and suggests truthful improvements.

## Setup on Windows 11
1. Install Python 3.10+ from python.org. During installation, select **Add Python to PATH**.
2. Extract the project ZIP into a folder.
3. Open Command Prompt in that folder.
4. Install dependencies: `python -m pip install -r requirements.txt`
5. Start the app: `python ai_resume_analyzer.py`

If `python` is not recognized, try `py` instead. No API key or paid service is required.

## How to use
1. Click **Upload Resume** and select a text-based PDF, DOCX, or TXT resume (under 10 MB).
2. Copy the full job description from a job posting and paste it into the large text box.
3. Click **Analyze Resume**.
4. Read the TF-IDF similarity percentage, matched skills, missing skills and suggestions.
5. Click **Save Report** to export a TXT report.
6. Improve your resume honestly, then upload the revised version and analyze again.

## What the score means
The percentage is cosine similarity between TF-IDF representations of the resume and job description. It is not an ATS score, qualification assessment, or likelihood of employment. A high score does not guarantee suitability.

## Known limitations
- Image-only/scanned PDFs need OCR; this project does not include OCR.
- DOCX headers, floating text boxes and complex layouts may not extract completely.
- Keyword matching is based on a curated list and exact phrases; synonyms can be missed.
- The app does not call any online service or automatically upload resumes.
- Resume content can be sensitive: do not commit real resumes or generated reports to GitHub.

## Project structure
- `ai_resume_analyzer.py`: Tkinter GUI and analysis logic
- `requirements.txt`: dependencies
- `README.md`: setup and usage
- `.gitignore`: excludes private resumes/reports and Python cache

## GitHub commit message
`Add AI Resume Analyzer with Tkinter and NLP`
