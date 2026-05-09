// Resume Classifier — Frontend JavaScript

const CAT_COLORS = {
  'Data Science':          { bg:'#E1F5EE', color:'#085041', bar:'#1D9E75' },
  'Software Engineering':  { bg:'#E6F1FB', color:'#042C53', bar:'#378ADD' },
  'Web Development':       { bg:'#EEEDFE', color:'#26215C', bar:'#7F77DD' },
  'Machine Learning':      { bg:'#E1F5EE', color:'#085041', bar:'#0F6E56' },
  'DevOps':                { bg:'#FAEEDA', color:'#412402', bar:'#EF9F27' },
  'Cybersecurity':         { bg:'#FCEBEB', color:'#501313', bar:'#E24B4A' },
  'Healthcare':            { bg:'#FBEAF0', color:'#4B1528', bar:'#D4537E' },
  'Finance':               { bg:'#FAEEDA', color:'#412402', bar:'#BA7517' },
  'Marketing':             { bg:'#FAECE7', color:'#4A1B0C', bar:'#D85A30' },
  'Education':             { bg:'#EAF3DE', color:'#173404', bar:'#639922' },
  'Human Resources':       { bg:'#EEEDFE', color:'#26215C', bar:'#534AB7' },
  'Project Management':    { bg:'#FAEEDA', color:'#412402', bar:'#854F0B' },
  'Sales':                 { bg:'#FAECE7', color:'#4A1B0C', bar:'#993C1D' },
  'Legal':                 { bg:'#F1EFE8', color:'#2C2C2A', bar:'#5F5E5A' },
  'Design':                { bg:'#FBEAF0', color:'#4B1528', bar:'#993356' },
  'Civil Engineering':     { bg:'#E6F1FB', color:'#042C53', bar:'#185FA5' },
  'Mechanical Engineering':{ bg:'#FAEEDA', color:'#412402', bar:'#EF9F27' },
  'Electrical Engineering':{ bg:'#E1F5EE', color:'#085041', bar:'#1D9E75' },
  'Architecture':          { bg:'#EEEDFE', color:'#26215C', bar:'#7F77DD' },
  'Accounting':            { bg:'#FAEEDA', color:'#412402', bar:'#BA7517' },
  'Operations':            { bg:'#F1EFE8', color:'#2C2C2A', bar:'#888780' },
  'Customer Service':      { bg:'#FBEAF0', color:'#4B1528', bar:'#D4537E' },
  'Research':              { bg:'#E6F1FB', color:'#042C53', bar:'#378ADD' },
  'Hospitality':           { bg:'#FAECE7', color:'#4A1B0C', bar:'#D85A30' },
  'Business Analysis':     { bg:'#E1F5EE', color:'#085041', bar:'#0F6E56' },
};
const DEFAULT_COLOR = { bg:'#E1F5EE', color:'#085041', bar:'#1D9E75' };

// Session stats
let totalAnalyzed = 0;
let totalConfidence = 0;
let history = [];

// ── Sample Resumes ───────────────────────────────────────────────────────────
const SAMPLES = {
  ds: `Name: Ali Hassan
Position: Data Scientist
Experience: 4 years at TechCorp Pakistan

Skills: Python, R, Machine Learning, TensorFlow, PyTorch, Scikit-learn, Pandas, NumPy, SQL, Tableau, Power BI, Statistics, Data Visualization, Deep Learning, NLP

Education: MS Data Science - LUMS, BS Computer Science - FAST NUCES

Projects:
- Customer Churn Prediction using Random Forest (92% accuracy)
- NLP Sentiment Analysis System for Urdu text
- Sales Forecasting using LSTM neural networks
- A/B Testing Framework for product recommendations

Certifications: Google Professional Data Analytics, AWS Machine Learning Specialty

Languages: Python (Expert), R (Intermediate), SQL (Expert)`,

  web: `Name: Sara Khan
Position: Full Stack Web Developer
Experience: 3 years freelance + 2 years at startup

Skills: HTML5, CSS3, JavaScript, TypeScript, React.js, Next.js, Node.js, Express, MongoDB, PostgreSQL, Git, Docker, AWS, REST APIs, GraphQL, Tailwind CSS, Redux, Webpack

Education: BS Software Engineering - COMSATS University

Projects:
- E-commerce platform with React + Node (5000+ users)
- Real-time chat application using Socket.io
- Portfolio website builder with drag-and-drop UI
- Payment gateway integration (JazzCash, EasyPaisa)

GitHub: 45+ public repositories, 200+ contributions/year`,

  hr: `Name: Fatima Malik
Position: HR Manager
Experience: 7 years in Human Resources

Skills: Recruitment, Talent Acquisition, Onboarding, Employee Relations, Performance Management, Payroll, HRIS, Workday, SAP HR, Labor Law, Compliance, Training & Development, Conflict Resolution, Compensation & Benefits

Education: MBA Human Resources - IBA Karachi

Achievements:
- Reduced employee turnover by 30% in 2 years
- Implemented automated recruitment pipeline
- Managed hiring for 200+ positions annually
- Developed company-wide performance review system
- Organized training programs for 500+ employees`,

  fin: `Name: Ahmed Raza
Position: Financial Analyst
Experience: 5 years in banking and finance

Skills: Financial Modeling, Excel, DCF Valuation, Bloomberg Terminal, SQL, Python, Financial Reporting, Budgeting, Forecasting, Risk Management, GAAP, IFRS, Investment Analysis, Portfolio Management, CFA Level 2

Education: BS Finance - IBA, CFA Level 2 Candidate

Experience:
- HBL Bank - Credit Risk Analyst (3 years)
- Al Meezan Investment - Fund Analyst (2 years)
- Built financial models for M&A transactions worth $50M+
- Monthly financial reporting for senior management`,
};

// ── Sample Loader ─────────────────────────────────────────────────────────────
function loadSample(key) {
  document.getElementById('cv-text').value = SAMPLES[key] || '';
}

// ── File Upload ───────────────────────────────────────────────────────────────
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');

dropZone.addEventListener('dragover', e => {
  e.preventDefault();
  dropZone.classList.add('dragging');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragging'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('dragging');
  const file = e.dataTransfer.files[0];
  if (file) uploadFile(file);
});
dropZone.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', e => {
  if (e.target.files[0]) uploadFile(e.target.files[0]);
});

async function uploadFile(file) {
  const formData = new FormData();
  formData.append('file', file);

  showLoading();
  try {
    const res = await fetch('/classify/file', { method: 'POST', body: formData });
    const data = await res.json();
    if (data.error) { showError(data.error); return; }
    showResult(data);
    dropZone.querySelector('.drop-title').textContent = `✓ ${file.name}`;
  } catch (err) {
    showError('Server error. Is app.py running?');
  }
}

// ── Classify Text ─────────────────────────────────────────────────────────────
async function classifyResume() {
  const text = document.getElementById('cv-text').value.trim();
  if (!text) { alert('Please paste resume text or upload a file.'); return; }
  if (text.length < 50) { alert('Please provide more resume content (at least 50 characters).'); return; }

  const btn = document.getElementById('classify-btn');
  btn.disabled = true;
  showLoading();

  try {
    const res = await fetch('/classify/text', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });
    const data = await res.json();
    if (data.error) { showError(data.error); btn.disabled = false; return; }
    showResult(data);
  } catch (err) {
    showError('Could not connect to server. Make sure app.py is running.');
  }
  btn.disabled = false;
}

// ── UI Helpers ────────────────────────────────────────────────────────────────
function showLoading() {
  document.getElementById('result-placeholder').style.display = 'none';
  document.getElementById('result-output').style.display = 'none';
  document.getElementById('loading').style.display = 'flex';
}

function showError(msg) {
  document.getElementById('loading').style.display = 'none';
  const ph = document.getElementById('result-placeholder');
  ph.style.display = 'flex';
  ph.innerHTML = `<div class="ph-icon">❌</div><p>${msg}</p>`;
}

function showResult(data) {
  document.getElementById('loading').style.display = 'none';
  document.getElementById('result-placeholder').style.display = 'none';

  const cat = data.topCategory;
  const conf = parseFloat(data.confidence).toFixed(1);
  const colors = CAT_COLORS[cat] || DEFAULT_COLOR;

  // Top result
  document.getElementById('top-cat').textContent = cat;
  document.getElementById('top-result').style.background = colors.bg;
  document.getElementById('top-conf-text').textContent = `Confidence: ${conf}%`;
  document.getElementById('conf-badge').textContent = `${conf}%`;
  document.getElementById('conf-badge').style.background = colors.bar;

  // Confidence bars
  const barsHTML = (data.topCategories || []).map(item => {
    const c = CAT_COLORS[item.category] || DEFAULT_COLOR;
    const pct = parseFloat(item.confidence).toFixed(1);
    return `<div class="bar-wrap">
      <div class="bar-row"><span>${item.category}</span><span>${pct}%</span></div>
      <div class="bar-track">
        <div class="bar-fill" style="width:0%;background:${c.bar}" data-width="${pct}"></div>
      </div>
    </div>`;
  }).join('');
  document.getElementById('conf-bars').innerHTML = barsHTML;

  // Animate bars after render
  setTimeout(() => {
    document.querySelectorAll('.bar-fill').forEach(el => {
      el.style.width = el.dataset.width + '%';
    });
  }, 50);

  // Keywords
  const kwHTML = (data.keywords || []).map(k => `<span class="kw-tag">${k}</span>`).join('');
  document.getElementById('keywords').innerHTML = kwHTML || '<span class="kw-tag">No keywords found</span>';

  document.getElementById('result-output').style.display = 'block';

  // Update stats
  totalAnalyzed++;
  totalConfidence += parseFloat(conf);
  document.getElementById('stat-total').textContent = totalAnalyzed;
  document.getElementById('stat-avg').textContent = (totalConfidence / totalAnalyzed).toFixed(0) + '%';

  // Add to history
  const snippet = (data.filename || document.getElementById('cv-text').value).substring(0, 45) + '…';
  history.unshift({ cat, conf, snippet, colors, timestamp: data.timestamp || new Date().toLocaleTimeString() });
  renderHistory();
}

function renderHistory() {
  if (history.length === 0) return;
  const rows = history.map((h, i) => `
    <tr>
      <td style="color:#9b9895;font-family:var(--mono)">${String(i + 1).padStart(2, '0')}</td>
      <td style="font-family:var(--mono);font-size:12px;max-width:180px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">${h.snippet}</td>
      <td><span class="cat-pill" style="background:${h.colors.bg};color:${h.colors.color}">${h.cat}</span></td>
      <td style="font-family:var(--mono);font-weight:600;color:${h.colors.bar}">${h.conf}%</td>
      <td style="font-family:var(--mono);font-size:11px;color:#9b9895">${h.timestamp}</td>
    </tr>`).join('');

  document.getElementById('history-container').innerHTML = `
    <table class="hist-table">
      <thead><tr>
        <th>#</th><th>Resume Snippet</th><th>Category</th><th>Confidence</th><th>Time</th>
      </tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
}

function clearHistory() {
  history = [];
  totalAnalyzed = 0;
  totalConfidence = 0;
  document.getElementById('stat-total').textContent = '0';
  document.getElementById('stat-avg').textContent = '—';
  document.getElementById('history-container').innerHTML =
    '<div class="empty-history">No classifications yet — upload a resume to get started</div>';
  document.getElementById('result-output').style.display = 'none';
  document.getElementById('result-placeholder').style.display = 'flex';
  document.getElementById('result-placeholder').innerHTML =
    '<div class="ph-icon">🔍</div><p>Upload or paste a resume to classify</p><p class="ph-sub">AI will detect the job category</p>';
}
