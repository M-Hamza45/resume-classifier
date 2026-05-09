# Resume Classifier — KNN AI Dashboard

A machine learning web app that classifies resumes into job categories using **K-Nearest Neighbors (KNN)** with **TF-IDF** text vectorization. Built with Python, Flask, and scikit-learn.

---

## Features

- **AI-powered classification** — KNN + TF-IDF model trained on resume data
- **25 job categories** — Data Science, Web Dev, Healthcare, Finance, and more
- **File upload support** — PDF, DOCX, TXT
- **Real-time confidence scores** — ranked bar chart of top categories
- **Keyword detection** — highlights detected skills from the resume
- **Session history** — tracks all classified resumes
- **Beautiful dashboard** — clean, responsive UI

---

## Project Structure

```
resume-classifier/
├── app.py                  # Flask backend server
├── requirements.txt        # Python dependencies
├── model/
│   └── train_model.py      # KNN model training script
├── templates/
│   └── index.html          # Dashboard HTML
├── static/
│   ├── css/style.css       # Stylesheet
│   └── js/app.js           # Frontend JavaScript
└── uploads/                # Temp file storage (auto-created)
```

---

## Setup & Run

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/resume-classifier.git
cd resume-classifier
```

### 2. Create virtual environment (recommended)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Train the KNN model
```bash
python model/train_model.py
```
This creates `model/resume_classifier.pkl` and `model/categories.pkl`.

### 5. Run the app
```bash
python app.py
```

### 6. Open in browser
```
http://localhost:5000
```

---

## How It Works

1. **Text Extraction** — Resume text is extracted from uploaded file or pasted input
2. **TF-IDF Vectorization** — Text converted to numerical feature vectors (bigrams, 5000 features)
3. **KNN Classification** — Finds K nearest neighbors using cosine similarity
4. **Confidence Scoring** — Returns probability scores for all categories
5. **Keyword Detection** — Pattern-matches known tech/soft skills in resume text

---

## Job Categories Supported

| Domain | Domain | Domain |
|--------|--------|--------|
| Data Science | Software Engineering | Web Development |
| Machine Learning | DevOps | Cybersecurity |
| Healthcare | Finance | Marketing |
| Education | Human Resources | Project Management |
| Sales | Legal | Design |
| Civil Engineering | Mechanical Engineering | Electrical Engineering |
| Architecture | Accounting | Operations |
| Customer Service | Research | Hospitality |
| Business Analysis | | |

---

## Tech Stack

- **Backend**: Python, Flask
- **ML Model**: scikit-learn (KNN + TF-IDF Pipeline)
- **File Parsing**: PyPDF2, python-docx
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Fonts**: Syne, DM Mono (Google Fonts)

---

## Improve the Model

To add more training data, edit `model/train_model.py` and add entries to `TRAINING_DATA`:

```python
("your skills and keywords here", "Category Name"),
```

Then re-run:
```bash
python model/train_model.py
```

---