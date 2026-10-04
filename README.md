# IntervAI – AI-Based Interview Simulator and Performance Analyzer

> An AI-powered mock interview platform that helps users practice interviews, evaluate their answers, identify weak areas, and improve their interview performance.

---

## 📌 Overview

**IntervAI** is a web-based AI interview simulation platform developed as a college project.

The system provides a realistic mock interview experience where users can select their preferred:

- Job role
- Interview type
- Difficulty level

The platform then conducts a structured interview, evaluates the submitted answers using NLP-based techniques, generates a performance score, provides feedback, highlights strengths and weaknesses, and stores interview history for future review.

The primary goal of IntervAI is to provide students and job seekers with an accessible way to practice interviews and understand where they need improvement.

---

## 🎯 Problem Statement

Many students and job seekers prepare for interviews by studying technical concepts but have limited opportunities to practice answering interview questions in a realistic environment.

Traditional interview preparation often lacks:

- Realistic interview simulation
- Immediate answer evaluation
- Structured performance analysis
- Identification of weak areas
- Consistent interview history
- Personalized improvement recommendations

IntervAI addresses these problems by combining an interactive interview simulator with automated NLP-based answer evaluation and performance analysis.

---

## 🚀 Key Features

### 🎤 Mock Interview Simulation

Users can configure an interview based on:

- Job Role
- Interview Type
- Difficulty Level

The system then presents questions sequentially.

### 🧠 NLP-Based Answer Evaluation

Submitted answers are analyzed using:

- TF-IDF vectorization
- Cosine similarity
- Keyword coverage
- Answer length analysis
- Sentence analysis
- Completeness-related rules

These metrics are combined to generate an overall performance score.

### 📊 Performance Analysis

After completing an interview, users receive:

- Overall score
- Performance level
- Answer analysis
- Strengths
- Weaknesses
- Improvement recommendations

### 📚 Interview History

Completed interviews are stored in the database so users can review previous attempts.

The history section provides information such as:

- Interview role
- Interview type
- Difficulty
- Date
- Score
- Performance
- Number of questions

### 📄 Detailed Interview Reports

Each completed interview has a detailed report containing question-by-question analysis.

The report can include:

- Submitted answer
- Word count
- Similarity score
- Keyword coverage
- Feedback
- Performance information
- Areas for improvement

### 🌙 Dark Mode

IntervAI includes a modern dark/light theme system with persistent theme preference.

### 🎨 Modern Responsive UI

The interface includes:

- Glassmorphism-inspired cards
- Gradient UI elements
- Responsive layouts
- Interactive buttons
- Custom AI-style cursor
- Smooth visual interactions

---

## 🧠 How IntervAI Works

```text
                ┌─────────────────────┐
                │       User          │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Interview Setup     │
                │ Role / Type / Level │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Question Selection  │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ User Submits Answer │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ NLP Evaluation      │
                │                     │
                │ • TF-IDF            │
                │ • Cosine Similarity │
                │ • Keywords          │
                │ • Length Analysis   │
                │ • Rule-based Score  │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Performance Score   │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Feedback & Analysis │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ History & Reports   │
                └─────────────────────┘