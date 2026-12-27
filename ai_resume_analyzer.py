"""Local resume analyzer: TF-IDF text similarity and transparent keyword checks."""
import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from collections import Counter
from datetime import datetime

from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity
from pypdf import PdfReader
from docx import Document

SKILLS = [
    'python','java','javascript','typescript','c++','c#','sql','sqlite','mysql',
    'postgresql','mongodb','excel','power bi','tableau','pandas','numpy',
    'scikit-learn','machine learning','deep learning','nlp','tensorflow','pytorch',
    'data analysis','data visualization','statistics','git','github','docker',
    'aws','azure','html','css','react','django','flask','fastapi','tkinter',
    'rest api','communication','leadership','project management','agile',
    'problem solving','customer service','testing','automation','linux',
    'data structures','algorithms','cloud computing','etl','spark','kubernetes'
]

def read_resume(path):
    ext = Path(path).suffix.lower()
    if ext == '.pdf':
        reader = PdfReader(path)
        if len(reader.pages) > 50:
            raise ValueError('Please select a resume with 50 pages or fewer.')
        return '\n'.join(page.extract_text() or '' for page in reader.pages)
    if ext == '.docx':
        doc = Document(path)
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                lines.extend(cell.text for cell in row.cells)
        return '\n'.join(lines)
    if ext == '.txt':
        return Path(path).read_text(encoding='utf-8-sig')
    raise ValueError('Only PDF, DOCX and TXT resumes are supported.')

def has_phrase(text, phrase):
    return re.search(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', text.lower()) is not None

def keywords(text, limit=18):
    words = re.findall(r'(?u)\b[a-z][a-z0-9+#.-]{2,}\b', text.lower())
    counts = Counter(w for w in words if w not in ENGLISH_STOP_WORDS and not w.isdigit())
    return [word for word, _ in counts.most_common(limit)]

def analyze(resume, job):
    if not resume.strip() or not job.strip():
        raise ValueError('Both resume text and job description are required.')
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
    try:
        matrix = vectorizer.fit_transform([resume, job])
    except ValueError:
        raise ValueError('Not enough meaningful text to analyze.')
    score = round(float(cosine_similarity(matrix[0], matrix[1])[0, 0]) * 100, 1)
    required = [skill for skill in SKILLS if has_phrase(job, skill)]
    matched = [skill for skill in required if has_phrase(resume, skill)]
    missing = [skill for skill in required if skill not in matched]
    job_terms = keywords(job)
    missing_terms = [word for word in job_terms if not has_phrase(resume, word)][:12]
    suggestions = []
    if missing:
        suggestions.append('Review these job-related skills. Add only those you genuinely have, with evidence: ' + ', '.join(missing) + '.')
    if missing_terms:
        suggestions.append('Review important job terms and explain relevant experience where accurate: ' + ', '.join(missing_terms) + '.')
    if len(resume.split()) < 150:
        suggestions.append('Your extracted resume is short. Check extraction and add concrete project accomplishments where appropriate.')
    if not re.search(r'(?i)\b(projects?|experience|education|skills)\b', resume):
        suggestions.append('Consider clear headings such as Skills, Projects, Experience, and Education.')
    suggestions.append('Use specific, truthful results in project bullets. Never claim skills or achievements you do not have.')
    return {'score':score, 'required':required, 'matched':matched, 'missing':missing,
            'missing_terms':missing_terms, 'suggestions':suggestions}

class ResumeApp:
    def __init__(self, root):
        self.root=root;root.title('AI Resume Analyzer | Local NLP');root.geometry('1000x760');root.minsize(750,600)
        self.resume_text='';self.report=''
        main=ttk.Frame(root,padding=12);main.pack(fill='both',expand=True)
        ttk.Label(main,text='AI Resume Analyzer',font=('Arial',20,'bold')).pack(anchor='w')
        ttk.Label(main,text='Compare your resume with a job description. All analysis stays on this computer.').pack(anchor='w',pady=(2,12))
        top=ttk.Frame(main);top.pack(fill='x')
        ttk.Button(top,text='Upload Resume (PDF / DOCX / TXT)',command=self.load).pack(side='left')
        self.filename=ttk.Label(top,text='No resume selected');self.filename.pack(side='left',padx=12)
        ttk.Label(main,text='Job Description (paste the job posting here):').pack(anchor='w',pady=(15,3))
        self.job=tk.Text(main,height=10,wrap='word');self.job.pack(fill='both',expand=True)
        buttons=ttk.Frame(main);buttons.pack(fill='x',pady=10)
        ttk.Button(buttons,text='Analyze Resume',command=self.run).pack(side='left',padx=(0,8))
        ttk.Button(buttons,text='Save Report (.txt)',command=self.save).pack(side='left')
        self.status=ttk.Label(buttons,text='Ready');self.status.pack(side='right')
        ttk.Label(main,text='Analysis Report:',font=('Arial',12,'bold')).pack(anchor='w',pady=(4,4))
        result_frame=ttk.Frame(main);result_frame.pack(fill='both',expand=True)
        self.result=tk.Text(result_frame,height=15,wrap='word',state='disabled')
        scrollbar=ttk.Scrollbar(result_frame,command=self.result.yview)
        self.result.configure(yscrollcommand=scrollbar.set)
        self.result.pack(side='left',fill='both',expand=True);scrollbar.pack(side='right',fill='y')
        ttk.Label(main,text='Note: Similarity is not an official ATS score or a hiring prediction.').pack(anchor='w',pady=8)
    def load(self):
        path=filedialog.askopenfilename(filetypes=[('Resumes','*.pdf *.docx *.txt')])
        if not path:return
        try:
            if Path(path).stat().st_size > 10*1024*1024:
                raise ValueError('File too large. Select a resume under 10 MB.')
            text=read_resume(path)
            if not text.strip():
                raise ValueError('No readable text found. Scanned PDFs may require OCR.')
            self.resume_text=text;self.filename.config(text=Path(path).name)
            self.status.config(text=f'Loaded {len(text.split())} words')
        except Exception as exc:
            messagebox.showerror('Cannot read resume',str(exc))
    def run(self):
        try:
            result=analyze(self.resume_text,self.job.get('1.0','end'))
            def line(title, values):return title + ('\n  ' + ', '.join(values) if values else '\n  None detected')
            parts=[f'RESUME MATCH ANALYSIS | {datetime.now():%Y-%m-%d %H:%M}',
                   f'TF-IDF COSINE SIMILARITY: {result["score"]}%',
                   'This is a text-similarity indicator, not a hiring probability.',
                   line('Skills mentioned in job description:',result['required']),
                   line('Skills found in both:',result['matched']),
                   line('Job skills not detected in resume:',result['missing']),
                   line('Other job keywords not detected:',result['missing_terms']),
                   'SUGGESTIONS:']
            parts.extend(f'{i}. {tip}' for i,tip in enumerate(result['suggestions'],1))
            self.report='\n\n'.join(parts)
            self.result.config(state='normal');self.result.delete('1.0','end');self.result.insert('1.0',self.report);self.result.config(state='disabled')
            self.status.config(text='Analysis complete')
        except Exception as exc:messagebox.showerror('Analysis error',str(exc))
    def save(self):
        if not self.report:
            messagebox.showwarning('No report','Analyze a resume first.');return
        path=filedialog.asksaveasfilename(defaultextension='.txt',initialfile='resume_analysis.txt',filetypes=[('Text files','*.txt')])
        if not path:return
        try:
            Path(path).write_text(self.report,encoding='utf-8');messagebox.showinfo('Saved','Report saved successfully.')
        except OSError as exc:messagebox.showerror('Save error',str(exc))

if __name__=='__main__':
    root=tk.Tk();ResumeApp(root);root.mainloop()
