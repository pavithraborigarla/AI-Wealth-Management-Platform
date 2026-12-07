
# AI-Driven Personalized Wealth Management and Financial Inclusion Platform

An AI-powered financial management web application designed to help users manage their income, expenses, savings, budgets, and financial goals.

The platform uses artificial intelligence to provide personalized financial insights and voice-based assistance, with a focus on the Indian financial ecosystem.

## Key Features

- User Registration and Login
- Personalized Financial Dashboard
- Income and Expense Management
- Savings Goal Tracking
- Budget Management
- Financial Reports with PDF Download
- Expense Visualization using Charts
- AI-Based Financial Insights
- Future Financial Prediction
- Unusual Spending Detection
- Budget Alerts
- Government Schemes Information
- Financial Health Analysis
- Personalized Financial Recommendations
- Financial Education Hub
- AI Voice Assistant
- Multilingual Support (English, Telugu, Hindi, Tamil)

## Technologies Used

### Frontend
- HTML
- CSS
- JavaScript
- Chart.js

### Backend
- Python
- Flask
- SQLite

### AI and Voice Technologies
- Ollama
- Llama 3.2
- Edge TTS

### Python Libraries
- ReportLab
- python-dotenv
- Werkzeug

## Project Structure

```text
AI-Wealth-Management-Platform/
│
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── database/
├── templates/
├── static/
├── models/
├── datasets/
│
└── venv/  (not uploaded)
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Wealth-Management-Platform.git
```

### 2. Open the Project Folder

```bash
cd AI-Wealth-Management-Platform
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root.

Add:

```env
SECRET_KEY=your_own_secret_key
```

Generate a secure key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 7. Install and Start Ollama

Install Ollama and download the model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running before using the AI voice assistant.

### 8. Run the Application

```bash
python app.py
```

Open your browser:

http://127.0.0.1:5000

## Security

- Passwords are stored using password hashing.
- Flask session security uses an environment-based secret key.
- Private environment files are excluded from Git.
- User financial records are separated by user account.

## Project Purpose

The goal of this project is to make personal financial management easier and more accessible through AI-powered insights, budgeting tools, financial education, and multilingual voice assistance.

## Disclaimer

This application is an educational and academic project. Financial predictions and recommendations are estimates and should not be considered professional financial advice.

## Author

Developed as a Final-Year B.Tech Computer Science and Engineering Project.
