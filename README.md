# 🚀 IntervAI

### AI-Based Interview Simulator & Performance Analyzer

<p align="center">
  <b>Practice. Analyze. Improve. Succeed.</b>
</p>

<p align="center">
  A web-based mock interview platform that simulates interviews, evaluates answers using NLP-based techniques, and provides structured performance feedback.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-Web%20Framework-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/NLP-TF--IDF%20%7C%20Cosine%20Similarity-8B5CF6?style=for-the-badge" alt="NLP">
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Deployment-Render-46E3B7?style=for-the-badge&logo=render&logoColor=black" alt="Render">
</p>

<p align="center">
  <a href="#-overview">Overview</a> •
  <a href="#-features">Features</a> •
  <a href="#-how-it-works">How It Works</a> •
  <a href="#-technology-stack">Tech Stack</a> •
  <a href="#-installation">Installation</a> •
  <a href="#-future-scope">Future Scope</a>
</p>

---

## 📌 Overview

**IntervAI** is a web-based interview simulation and performance analysis platform developed as a college project.

The application allows users to practice mock interviews by selecting an interview configuration such as:

- 🎯 Job Role
- 📝 Interview Type
- 📊 Difficulty Level

Users then answer a series of interview questions. Their responses are evaluated using NLP-based text analysis techniques, after which IntervAI generates a performance score, feedback, strengths, weaknesses, and recommendations.

The platform also stores completed interviews so users can review their previous attempts and analyze their performance over time.

---

## 🎯 Problem Statement

Interview preparation is often limited to reading questions and studying concepts. Many students do not have an accessible environment where they can repeatedly practice answering interview questions and receive structured feedback.

Traditional preparation methods may lack:

- Realistic interview simulation
- Immediate answer analysis
- Objective performance indicators
- Identification of weak areas
- Structured feedback
- Historical performance tracking

**IntervAI** aims to address these challenges by combining an interactive mock interview workflow with automated NLP-based answer evaluation and performance analysis.

---

## 💡 Solution

IntervAI provides a complete interview-practice workflow:

```text
Configure Interview
       ↓
Answer Interview Questions
       ↓
Submit Responses
       ↓
NLP-Based Evaluation
       ↓
Performance Scoring
       ↓
Feedback & Recommendations
       ↓
Save Interview History
       ↓
Review Detailed Report

This allows users to practice repeatedly and understand how their answers perform against the expected content.

✨ Features
Feature	Description
🎤 Mock Interviews	Conduct structured interviews through an interactive web interface
🎯 Role Selection	Configure interviews according to the selected job role
📝 Interview Types	Support different interview categories
📊 Difficulty Levels	Configure interviews according to difficulty
🧠 NLP Evaluation	Analyze answers using NLP-based techniques
📐 TF-IDF	Convert text into numerical representations for comparison
🔗 Cosine Similarity	Measure similarity between submitted and reference content
🔑 Keyword Coverage	Analyze coverage of important concepts/keywords
📏 Answer Analysis	Analyze answer length and sentence-level characteristics
🏆 Performance Score	Generate an overall performance score
💬 Feedback	Provide structured feedback based on evaluation results
💪 Strengths	Identify areas where the response performed well
⚠️ Weaknesses	Identify areas requiring improvement
💡 Recommendations	Provide suggestions for improving future answers
📚 Interview History	Store and review previous interviews
📄 Detailed Reports	View question-by-question interview analysis
📊 Dashboard	Present interview statistics and performance information
🌙 Dark Mode	Modern dark/light theme support
🖱️ Custom Cursor	AI-inspired interactive cursor experience
📱 Responsive UI	Designed to work across different screen sizes
🧠 NLP-Based Answer Evaluation

IntervAI's current evaluation system uses NLP-based text analysis and rule-based scoring.

It is important to distinguish this from a trained machine-learning or large-language model system.

The current evaluator combines multiple signals to estimate answer quality.

1. TF-IDF

Term Frequency–Inverse Document Frequency (TF-IDF) is used to represent text based on the importance of words within the available text.

This allows the system to convert textual answers into numerical feature representations.

2. Cosine Similarity

Cosine similarity is used to measure how closely the submitted answer aligns with the reference content.

Conceptually:

Submitted Answer
       +
Reference Answer
       ↓
TF-IDF Representation
       ↓
Cosine Similarity
       ↓
Text Similarity Score

A higher similarity indicates greater textual alignment with the reference content.

3. Keyword Coverage

The evaluator checks whether important keywords associated with the expected answer appear in the submitted response.

This helps determine whether the answer covers important concepts.

4. Answer Length Analysis

The system also considers answer length and sentence characteristics.

Extremely short responses may indicate insufficient explanation, while sufficiently detailed responses can receive better completeness-related evaluation.

5. Rule-Based Scoring

The evaluation metrics are combined using predefined rules to generate an overall score.

The resulting score is mapped into performance categories such as:

Excellent
Good
Average
Needs Improvement
Poor
🏗️ System Architecture
                    ┌─────────────────────┐
                    │        User         │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Flask Web App     │
                    │      Interface      │
                    └──────────┬──────────┘
                               │
              ┌────────────────┴────────────────┐
              │                                 │
              ▼                                 ▼
    ┌───────────────────┐             ┌───────────────────┐
    │ Interview Routes  │             │ Dashboard / Auth  │
    └─────────┬─────────┘             └─────────┬─────────┘
              │                                 │
              └────────────────┬────────────────┘
                               ▼
                    ┌─────────────────────┐
                    │ Evaluation Service  │
                    │                     │
                    │ • TF-IDF            │
                    │ • Cosine Similarity │
                    │ • Keywords          │
                    │ • Rule-Based Score  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Feedback &          │
                    │ Recommendations     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ SQLite Database     │
                    │                     │
                    │ • Interviews        │
                    │ • Answers           │
                    │ • Scores            │
                    │ • History           │
                    └─────────────────────┘
🔄 How It Works
Step 1 — Interview Setup

The user configures the interview by selecting:

Job Role
   ↓
Interview Type
   ↓
Difficulty Level
Step 2 — Question Selection

The application selects questions according to the configured interview parameters.

Questions are presented sequentially to the user.

Step 3 — Answer Submission

The user submits an answer for each question.

The system records the response for evaluation and interview history.

Step 4 — NLP Evaluation

Each response is analyzed using:

TF-IDF
   +
Cosine Similarity
   +
Keyword Coverage
   +
Answer Length / Completeness Analysis
   +
Rule-Based Scoring
Step 5 — Performance Analysis

The evaluator produces metrics and an overall performance score.

The score is categorized into a performance level.

Step 6 — Feedback

IntervAI generates structured information including:

Strengths
Weaknesses
Feedback
Recommendations
Step 7 — History & Reports

The completed interview is stored in the database.

Users can later access:

Previous interviews
Scores
Performance
Submitted answers
Question-wise analysis
Feedback
Recommendations
🖥️ Application Modules
🏠 Landing Page

Introduces IntervAI and explains the purpose and capabilities of the platform.

⚙️ Interview Setup

Allows users to configure their mock interview.

🎤 Interview Interface

Presents interview questions and collects user responses.

🏆 Results

Displays the overall performance score and evaluation summary.

📈 Dashboard

Provides an overview of interview performance and statistics.

📚 Interview History

Displays previously completed interviews.

📄 Detailed Report

Provides question-by-question evaluation and feedback.

🛠️ Technology Stack
Frontend
HTML5
CSS3
JavaScript
Responsive Web Design
Backend
Python
Flask
NLP / Machine Learning
Scikit-learn
TF-IDF Vectorization
Cosine Similarity
Rule-based text analysis
Database
SQLite
Production Server
Gunicorn
Deployment
Render
Version Control
Git
GitHub
📂 Project Structure
IntervAI/
│
├── app.py
├── config.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── data/
│   └── questions.py
│
├── database/
│   └── intervai.db
│
├── models/
│   └── database.py
│
├── routes/
│   ├── auth.py
│   ├── dashboard.py
│   └── interview.py
│
├── services/
│   ├── evaluator.py
│   ├── feedback.py
│   └── recommendation.py
│
├── templates/
│   ├── completed.html
│   ├── dashboard.html
│   ├── history.html
│   ├── interview_detail.html
│   ├── interview.html
│   ├── index.html
│   ├── login.html
│   ├── profile.html
│   └── setup.html
│
└── static/
    ├── css/
    │   └── style.css
    │
    ├── js/
    │   └── script.js
    │
    └── images/
⚙️ Installation
Prerequisites

Make sure the following are installed:

Python 3.x
pip
Git
1. Clone the Repository
git clone https://github.com/saksham-web-dev/IntervAI.git
cd IntervAI
2. Create a Virtual Environment
Windows
python -m venv venv

Activate it:

venv\Scripts\activate
macOS / Linux
python3 -m venv venv

Activate it:

source venv/bin/activate
3. Install Dependencies
pip install -r requirements.txt
4. Configure Environment Variables

For local development, configure the application's secret key as required by the project configuration.

Example:

SECRET_KEY=your-secret-key

For production, use a strong randomly generated secret key and store it securely as an environment variable.

▶️ Run Locally

Start the Flask application:

python app.py

Then open the local URL shown by Flask in your browser.

Typical development URL:

http://127.0.0.1:5000
📦 Dependencies

The project currently uses the following major packages:

Flask
scikit-learn
gunicorn

The complete dependency list is available in:

requirements.txt
🗄️ Database

IntervAI currently uses SQLite for application data.

The database layer is implemented in:

models/database.py

The system stores information associated with:

Interviews
Interview answers
Scores
Evaluation results
Performance
Interview history
🌐 Deployment

IntervAI is configured as a Flask web application and can be deployed using Gunicorn.

Build Command
pip install -r requirements.txt
Production Start Command
gunicorn app:app

The project has been deployed using Render.

Note: SQLite is suitable for the current academic/demo deployment. A production-scale version can migrate to PostgreSQL or another persistent database.

📸 Screenshots

The following screenshots are recommended for documenting the application:

Screen	Description
🏠 Landing Page	Main IntervAI introduction
⚙️ Interview Setup	Role, type and difficulty selection
🎤 Interview	Question and answer interface
🏆 Results	Final performance result
📊 Dashboard	Performance overview
📚 History	Previous interviews
📄 Detailed Report	Question-wise analysis
Suggested Repository Structure
docs/
└── screenshots/
    ├── landing-page.png
    ├── interview-setup.png
    ├── interview.png
    ├── results.png
    ├── dashboard.png
    ├── history.png
    └── detailed-report.png
⚠️ Current Limitations

The current version focuses on demonstrating the complete interview simulation and NLP-based performance analysis workflow.

Current limitations include:

Evaluation is based on text similarity, keywords, answer characteristics and predefined rules.
The current evaluator is not a trained large language model.
Voice-based interviews are not currently implemented.
Resume-based question generation is not currently implemented.
Job-description-based interview customization is not currently implemented.
Advanced cloud database infrastructure is not currently implemented.
🔮 Future Scope

IntervAI has significant potential for expansion.

🤖 LLM-Based Semantic Evaluation

Integrate a Large Language Model to evaluate:

Semantic correctness
Context
Relevance
Explanation quality
Technical depth

This could provide more sophisticated evaluation than text similarity alone.

🎙️ Voice-Based Interviews

Add:

Speech recognition
Voice responses
Speaking analysis
Pronunciation analysis
Speaking pace
Filler-word detection

This would make the experience closer to a real interview.

🧑‍💼 AI Interviewer

Develop an adaptive AI interviewer capable of:

Asking follow-up questions
Reacting to previous answers
Changing difficulty dynamically
Conducting conversational interviews
📄 Resume-Based Interviews

Allow users to upload a resume and generate questions based on:

Skills
Projects
Education
Certifications
Experience
💼 Job Description Analysis

Allow users to provide a job description and generate a customized interview based on the required:

Skills
Technologies
Responsibilities
Experience level
📈 Advanced Performance Analytics

Future versions could track performance over multiple interviews and visualize:

Score progression
Weak areas
Strong areas
Skill-specific improvement
Interview consistency
☁️ Scalable Infrastructure

The application can eventually migrate from SQLite to a production database such as PostgreSQL and introduce scalable cloud infrastructure.

👥 Multi-User Platform

Future versions could provide:

Advanced user profiles
Personalized interview plans
User-specific analytics
Saved interview configurations
Personalized recommendations
🎓 Academic Project

IntervAI was developed as a college academic project to demonstrate the practical implementation of:

Full-stack web development
Python Flask application architecture
Database integration
Natural Language Processing
Text similarity analysis
Rule-based evaluation
Performance analytics
Responsive UI design
Git/GitHub version control
Cloud deployment

The project follows a modular structure so that more advanced AI capabilities can be integrated in future versions.

📌 Project Highlights
┌──────────────────────────────────────────────┐
│                 INTERVAI                     │
│                                              │
│  🎤 Mock Interview Simulation               │
│  🎯 Role-Based Interview Configuration      │
│  📊 Difficulty-Based Questions              │
│  🧠 NLP-Based Answer Evaluation             │
│  📐 TF-IDF Analysis                         │
│  🔗 Cosine Similarity                       │
│  🔑 Keyword Coverage                        │
│  🏆 Automated Performance Scoring           │
│  💬 Structured Feedback                     │
│  💪 Strength & Weakness Analysis            │
│  💡 Improvement Recommendations             │
│  📚 Interview History                       │
│  📄 Detailed Interview Reports              │
│  📈 Performance Dashboard                   │
│  🌙 Dark Mode                               │
│  📱 Responsive Interface                    │
│  ☁️ Cloud Deployment                        │
│                                              │
└──────────────────────────────────────────────┘
🧪 Evaluation Philosophy

IntervAI is designed around the idea that interview preparation should be measurable.

Instead of simply completing an interview, users receive structured information about their responses.

Practice
   ↓
Measure
   ↓
Understand
   ↓
Improve
   ↓
Practice Again

This creates a continuous interview-preparation cycle.

🔐 Security Considerations

The project follows basic application security practices such as:

Environment-based secret configuration
Password handling through the application authentication layer
Separation of application modules
Avoiding unnecessary sensitive configuration in source control
.gitignore configuration for local/environment-specific files

For a production-scale system, additional security measures would be required.

📈 Project Status
Current Status: 🟢 Functional Academic Project

Implemented:

 Flask Web Application
 Interview Setup
 Interview Simulation
 Answer Submission
 NLP-Based Evaluation
 Performance Scoring
 Feedback
 Recommendations
 Dashboard
 Interview History
 Detailed Reports
 SQLite Database
 Dark Mode
 Responsive UI
 GitHub Repository
 Cloud Deployment

Planned:

 LLM-Based Semantic Evaluation
 Voice Interviews
 Resume-Based Questions
 Job Description Analysis
 Adaptive AI Interviewer
 Advanced Analytics
 Production-Grade Database
👨‍💻 Author
Saksham Upadhyay

Project: IntervAI – AI-Based Interview Simulator and Performance Analyzer

Developed as an academic project with a focus on combining web development, NLP-based evaluation, database integration, and modern user interface design.

📄 License

This project was developed for educational and academic purposes.

⭐ Support

If you find the project interesting, consider giving the repository a ⭐ on GitHub.

<p align="center">
🚀 IntervAI

Practice. Analyze. Improve. Succeed.

</p> ```