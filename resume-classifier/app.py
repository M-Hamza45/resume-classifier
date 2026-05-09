"""
Resume Classifier - Flask Backend
Run: python app.py
"""

from flask import Flask, render_template, request, jsonify
import pickle
import os
import re
import json
from datetime import datetime

# Optional PDF/DOCX support
try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    from docx import Document
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB
app.config['UPLOAD_FOLDER'] = 'uploads'

os.makedirs('uploads', exist_ok=True)

# ── Load Model ────────────────────────────────────────────────────────────────
MODEL = None
CATEGORIES = []

def load_model():
    global MODEL, CATEGORIES
    model_path = 'model/resume_classifier.pkl'
    cat_path   = 'model/categories.pkl'

    if not os.path.exists(model_path):
        print("[!] Model not found. Run: python model/train_model.py")
        return False

    with open(model_path, 'rb') as f:
        MODEL = pickle.load(f)
    with open(cat_path, 'rb') as f:
        CATEGORIES = pickle.load(f)

    print(f"[+] Model loaded. Categories: {len(CATEGORIES)}")
    return True


# ── Text Utilities ────────────────────────────────────────────────────────────
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_text_from_pdf(file_path):
    if not PDF_SUPPORT:
        return None
    try:
        text = []
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text.append(page.extract_text() or '')
        return ' '.join(text)
    except Exception as e:
        print(f"[!] PDF error: {e}")
        return None


def extract_text_from_docx(file_path):
    if not DOCX_SUPPORT:
        return None
    try:
        doc = Document(file_path)
        return ' '.join([para.text for para in doc.paragraphs])
    except Exception as e:
        print(f"[!] DOCX error: {e}")
        return None


def extract_keywords(text):
    """Extract relevant keywords from resume text"""
    tech_skills = [
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'golang', 'rust', 'php', 'ruby', 'swift', 'kotlin',
        'react', 'vue', 'angular', 'nodejs', 'django', 'flask', 'spring', 'laravel', 'nextjs',
        'tensorflow', 'pytorch', 'scikit-learn', 'keras', 'pandas', 'numpy', 'matplotlib',
        'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins', 'git',
        'machine learning', 'deep learning', 'nlp', 'computer vision', 'data science',
        'html', 'css', 'rest api', 'graphql', 'microservices', 'ci/cd',
        'excel', 'tableau', 'power bi', 'sap', 'salesforce', 'jira',
        'agile', 'scrum', 'devops', 'linux', 'bash',
        'photoshop', 'illustrator', 'figma', 'sketch', 'autocad', 'revit',
        'matlab', 'solidworks', 'ansys', 'catia',
    ]
    soft_skills = [
        'leadership', 'communication', 'teamwork', 'problem solving', 'project management',
        'analytical', 'critical thinking', 'time management', 'negotiation', 'presentation',
    ]

    text_lower = text.lower()
    found = []

    for skill in tech_skills + soft_skills:
        if skill in text_lower:
            found.append(skill.title())

    return found[:15]  # Return top 15 keywords


def classify_resume(text):
    """Classify resume text using KNN model"""
    if MODEL is None:
        return None

    cleaned = clean_text(text)

    # Get prediction probabilities
    proba = MODEL.predict_proba([cleaned])[0]
    classes = MODEL.classes_

    # Sort by confidence
    results = sorted(zip(classes, proba), key=lambda x: x[1], reverse=True)

    top_category  = results[0][0]
    top_confidence = round(results[0][1] * 100, 1)

    top_categories = [
        {'category': cat, 'confidence': round(conf * 100, 1)}
        for cat, conf in results[:5]
        if conf > 0.01
    ]

    keywords = extract_keywords(text)

    return {
        'topCategory':   top_category,
        'confidence':    top_confidence,
        'topCategories': top_categories,
        'keywords':      keywords,
        'timestamp':     datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }


# ── Routes ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    model_ready = MODEL is not None
    return render_template('index.html', model_ready=model_ready, categories=CATEGORIES)


@app.route('/classify/text', methods=['POST'])
def classify_text():
    if MODEL is None:
        return jsonify({'error': 'Model not loaded. Run: python model/train_model.py'}), 503

    data = request.get_json()
    text = (data or {}).get('text', '').strip()

    if not text or len(text) < 50:
        return jsonify({'error': 'Please provide more resume text (at least 50 characters).'}), 400

    result = classify_resume(text)
    if result is None:
        return jsonify({'error': 'Classification failed.'}), 500

    return jsonify(result)


@app.route('/classify/file', methods=['POST'])
def classify_file():
    if MODEL is None:
        return jsonify({'error': 'Model not loaded. Run: python model/train_model.py'}), 503

    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded.'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    filename  = file.filename.lower()
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(save_path)

    text = None
    if filename.endswith('.pdf'):
        text = extract_text_from_pdf(save_path)
    elif filename.endswith('.docx'):
        text = extract_text_from_docx(save_path)
    elif filename.endswith('.txt'):
        with open(save_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()

    # Cleanup
    try:
        os.remove(save_path)
    except Exception:
        pass

    if not text or len(text.strip()) < 50:
        return jsonify({'error': 'Could not extract text from file. Try pasting text directly.'}), 400

    result = classify_resume(text)
    result['filename'] = file.filename
    return jsonify(result)


@app.route('/categories')
def get_categories():
    return jsonify({'categories': CATEGORIES})


@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'model_loaded': MODEL is not None})


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("  Resume Classifier - Starting Server")
    print("=" * 60)

    if not load_model():
        print("\n[!] Please run training first:")
        print("    python model/train_model.py\n")
    else:
        print("[+] Model ready!")

    print("\n[*] Starting Flask server...")
    print("[*] Open browser: http://localhost:5000\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
