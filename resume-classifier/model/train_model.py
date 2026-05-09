"""
Resume Classifier - KNN Model Training Script
Run this first: python model/train_model.py
"""

import pandas as pd
import numpy as np
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import Pipeline
import re

# ── Sample training data (expand this with real resume data) ─────────────────
TRAINING_DATA = [
    # Data Science
    ("python pandas numpy scikit-learn data analysis machine learning statistics matplotlib seaborn jupyter notebook data visualization regression classification clustering", "Data Science"),
    ("data scientist sql python r statistics hypothesis testing a/b testing tableau power bi big data hadoop spark", "Data Science"),
    ("machine learning deep learning neural networks tensorflow keras model training data preprocessing feature engineering", "Data Science"),
    ("data analysis business intelligence reporting kpi dashboard excel pivot tables data cleaning etl pipeline", "Data Science"),
    ("python statistics probability bayesian inference time series forecasting predictive modeling xgboost random forest", "Data Science"),
    ("data mining text mining natural language processing sentiment analysis topic modeling word2vec bert", "Data Science"),

    # Software Engineering
    ("java spring boot microservices rest api docker kubernetes ci/cd jenkins git agile scrum software development", "Software Engineering"),
    ("software engineer c++ algorithms data structures system design object oriented programming unit testing", "Software Engineering"),
    ("backend development python django flask postgresql mysql redis celery rabbitmq software architecture", "Software Engineering"),
    ("java python c# .net software development agile kanban code review github bitbucket jira confluence", "Software Engineering"),
    ("golang rust systems programming concurrency multithreading memory management performance optimization", "Software Engineering"),
    ("android ios mobile development kotlin swift react native flutter app store google play", "Software Engineering"),

    # Web Development
    ("html css javascript react vue angular nodejs express mongodb frontend backend web development", "Web Development"),
    ("web developer typescript nextjs tailwindcss webpack sass responsive design ui ux bootstrap", "Web Development"),
    ("full stack developer php laravel mysql jquery wordpress web hosting domain cpanel", "Web Development"),
    ("react redux graphql apollo client side rendering server side rendering web performance seo", "Web Development"),
    ("css animations svg canvas webgl three.js frontend design pixel perfect cross browser compatibility", "Web Development"),

    # Machine Learning
    ("deep learning convolutional neural networks image recognition computer vision opencv pytorch transfer learning", "Machine Learning"),
    ("nlp transformer bert gpt language model fine tuning hugging face text classification named entity recognition", "Machine Learning"),
    ("reinforcement learning q-learning policy gradient actor critic openai gym reward function", "Machine Learning"),
    ("generative adversarial networks gans variational autoencoders image generation stable diffusion", "Machine Learning"),
    ("mlops model deployment model monitoring drift detection mlflow kubeflow airflow feature store", "Machine Learning"),

    # DevOps
    ("devops aws azure gcp kubernetes docker terraform ansible ci/cd pipeline infrastructure as code monitoring", "DevOps"),
    ("site reliability engineering sre linux bash scripting prometheus grafana elk stack logging alerting", "DevOps"),
    ("cloud architecture aws ec2 s3 lambda rds cloudformation vpc security iam cost optimization", "DevOps"),
    ("jenkins github actions gitlab ci azure devops deployment automation testing continuous integration", "DevOps"),

    # Cybersecurity
    ("cybersecurity penetration testing ethical hacking kali linux metasploit network security firewall", "Cybersecurity"),
    ("information security iso 27001 soc 2 risk assessment vulnerability management siem splunk", "Cybersecurity"),
    ("network security wireshark nmap intrusion detection system ids ips incident response forensics", "Cybersecurity"),
    ("application security owasp web application firewall code review security testing burp suite", "Cybersecurity"),

    # Healthcare
    ("doctor physician clinical medicine patient care diagnosis treatment hospital healthcare medical", "Healthcare"),
    ("nurse nursing patient care medication administration icu emergency room healthcare clinical", "Healthcare"),
    ("pharmacist pharmacy medication dispensing drug interaction patient counseling clinical pharmacy", "Healthcare"),
    ("medical laboratory technician pathology blood tests diagnostic testing medical equipment", "Healthcare"),
    ("healthcare administrator hospital management medical billing coding icd cpt ehr emr", "Healthcare"),

    # Finance
    ("financial analyst excel financial modeling valuation dcf equity research investment banking", "Finance"),
    ("accountant cpa gaap financial statements balance sheet income statement audit tax preparation", "Finance"),
    ("investment management portfolio management asset allocation risk management hedge fund", "Finance"),
    ("banking relationship manager credit analysis loan underwriting financial products compliance", "Finance"),
    ("chartered accountant acca cfa financial reporting budgeting forecasting variance analysis", "Finance"),

    # Marketing
    ("digital marketing seo sem google ads facebook ads social media marketing content marketing", "Marketing"),
    ("marketing manager brand management campaign management market research consumer insights", "Marketing"),
    ("email marketing mailchimp hubspot crm marketing automation lead generation conversion rate", "Marketing"),
    ("product marketing go to market strategy positioning messaging competitive analysis", "Marketing"),

    # Human Resources
    ("human resources hr recruitment talent acquisition onboarding employee relations performance management", "Human Resources"),
    ("hr manager payroll benefits administration hris workday successfactors compliance labor law", "Human Resources"),
    ("recruiter sourcing linkedin boolean search applicant tracking system ats interview coordination", "Human Resources"),

    # Project Management
    ("project manager pmp agile scrum kanban risk management stakeholder management project planning", "Project Management"),
    ("program manager portfolio management resource allocation budget management delivery roadmap", "Project Management"),
    ("business analyst requirements gathering user stories process mapping stakeholder interviews", "Project Management"),

    # Design
    ("graphic designer adobe photoshop illustrator indesign logo design branding visual identity", "Design"),
    ("ui ux designer figma sketch adobe xd wireframing prototyping user research usability testing", "Design"),
    ("product designer interaction design design system component library accessibility wcag", "Design"),

    # Education
    ("teacher educator curriculum development lesson planning classroom management student assessment", "Education"),
    ("professor lecturer research publication academic writing grant writing phd university", "Education"),
    ("instructional designer elearning lms articulate storyline canvas blackboard training development", "Education"),

    # Sales
    ("sales representative b2b b2c cold calling lead generation crm salesforce quota achievement", "Sales"),
    ("account executive enterprise sales solution selling negotiation contract management revenue", "Sales"),
    ("business development partnerships strategic alliances market expansion revenue growth", "Sales"),

    # Legal
    ("lawyer attorney litigation contract drafting legal research corporate law mergers acquisitions", "Legal"),
    ("paralegal legal assistant case management court filings discovery document review", "Legal"),
    ("compliance officer regulatory affairs legal compliance risk management corporate governance", "Legal"),

    # Civil Engineering
    ("civil engineer structural design autocad revit construction project management site supervision", "Civil Engineering"),
    ("structural engineer reinforced concrete steel design foundation analysis seismic design", "Civil Engineering"),

    # Mechanical Engineering
    ("mechanical engineer solidworks catia ansys cfd simulation manufacturing design thermal analysis", "Mechanical Engineering"),
    ("manufacturing engineer lean six sigma process improvement quality control production planning", "Mechanical Engineering"),

    # Electrical Engineering
    ("electrical engineer circuit design pcb layout matlab simulink power systems embedded systems", "Electrical Engineering"),
    ("electronics engineer fpga vhdl verilog microcontroller arduino raspberry pi iot", "Electrical Engineering"),

    # Architecture
    ("architect autocad revit bim architectural design urban planning construction documents", "Architecture"),
    ("interior designer space planning furniture selection 3d rendering autocad sketchup", "Architecture"),

    # Accounting
    ("accountant bookkeeping quickbooks xero accounts payable receivable bank reconciliation tax", "Accounting"),
    ("auditor internal audit external audit risk assessment control testing financial audit", "Accounting"),

    # Operations
    ("operations manager supply chain logistics inventory management procurement warehouse", "Operations"),
    ("operations analyst process improvement kpi monitoring reporting dashboard operations strategy", "Operations"),

    # Customer Service
    ("customer service representative help desk support ticket zendesk freshdesk communication", "Customer Service"),
    ("customer success manager onboarding retention churn reduction product adoption nps csat", "Customer Service"),

    # Research
    ("researcher research methodology literature review data collection survey design phd", "Research"),
    ("scientist research laboratory experiments publications peer review grant writing stem", "Research"),

    # Hospitality
    ("hotel manager hospitality tourism food beverage restaurant management front desk operations", "Hospitality"),
    ("chef cook culinary arts kitchen management menu planning food safety haccp", "Hospitality"),
]


def clean_text(text):
    """Clean and preprocess text"""
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def train_model():
    print("=" * 60)
    print("  Resume Classifier - KNN Model Training")
    print("=" * 60)

    # Prepare data
    texts = [clean_text(item[0]) for item in TRAINING_DATA]
    labels = [item[1] for item in TRAINING_DATA]

    print(f"\n[+] Training samples: {len(texts)}")
    print(f"[+] Categories: {len(set(labels))}")
    print(f"    {sorted(set(labels))}\n")

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=None
    )

    # Build Pipeline: TF-IDF + KNN
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True,
            stop_words='english'
        )),
        ('knn', KNeighborsClassifier(
            n_neighbors=3,
            metric='cosine',
            algorithm='brute',
            weights='distance'
        ))
    ])

    # Train
    print("[*] Training KNN model...")
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"[+] Test Accuracy: {accuracy * 100:.1f}%\n")

    if len(set(y_test)) > 1:
        print("[+] Classification Report:")
        print(classification_report(y_test, y_pred, zero_division=0))

    # Save model
    os.makedirs('model', exist_ok=True)
    model_path = 'model/resume_classifier.pkl'
    with open(model_path, 'wb') as f:
        pickle.dump(pipeline, f)

    # Save categories list
    categories = sorted(set(labels))
    with open('model/categories.pkl', 'wb') as f:
        pickle.dump(categories, f)

    print(f"[+] Model saved to: {model_path}")
    print(f"[+] Categories saved to: model/categories.pkl")
    print("\n[✓] Training complete! Run: python app.py\n")

    return pipeline, categories


if __name__ == '__main__':
    train_model()
