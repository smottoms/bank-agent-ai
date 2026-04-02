# 🏦 Banking Customer Support AI Agent  
### Multi-Agent AI System for Automated Banking Assistance

An intelligent **AI-powered banking assistant** built using a **multi-agent architecture** that helps users with banking queries, support tickets, and feedback management.

---

## 🚀 Features

🤖 **AI Chat Assistant**
- Handles customer queries in natural language  
- Context-aware responses using LLM  

🧠 **Multi-Agent Architecture**
- Separate agents for:
  - Customer Support  
  - Ticket Management  
  - Feedback Analysis  
- Task delegation using LangGraph  

📄 **Ticket Management System**
- Create support tickets  
- Track issue status  
- Store data using SQLite  

⭐ **Feedback & Review System**
- Collect user ratings  
- Store feedback for analysis  

💾 **Database Integration**
- SQLite database (`app.db`, `tickets.db`)  
- Persistent storage for tickets & reviews  

📊 **Streamlit Dashboard**
- Interactive UI for users  
- Real-time interface  

---

## 🧠 System Architecture

```
User Input
   ↓
LLM Classifier (Agent)
   ↓
LangGraph Routing
   ├── Feedback Agent
   ├── Ticket Creation Agent
   └── Query Agent
   ↓
Database (SQLite)
   ↓
Response to User
```

---

## 🧩 Tech Stack

- Python  
- LangChain / LangGraph  
- OpenAI API  
- Streamlit  
- SQLite  
- dotenv (Environment Management)  

---

## 📁 Project Structure

```
bank-agent-ai/
│
├── app.py              # Main Streamlit app
├── app.db              # Database (ignored in Git)
├── tickets.db          # Ticket database (ignored)
├── requirements.txt
│
├── .env.example        # API key template
├── .gitignore
└── README.md
```

---

## 🔑 Setup API Key (IMPORTANT)

This project requires an OpenAI API key.

### Step 1: Create `.env` file

Create a file in the root directory:

.env

### Step 2: Add your API key

OPENAI_API_KEY=your-api-key-here

---

## ⚙️ Installation & Run

### 1️⃣ Install dependencies

pip install -r requirements.txt

### 2️⃣ Run the app

streamlit run app.py

---

## 🧪 Example Use Cases

### 📌 Feedback Submission
User: Rating 2, Service was slow  
AI: Creates ticket + assigns ID  

### 📌 Ticket Tracking
User: Check ticket 1  
AI: Returns status from database  

### 📌 Positive Feedback
User: Great service!  
AI: Responds with thank-you message  

---

## 🛡️ Security

- API keys are stored using `.env`  
- `.env` is excluded via `.gitignore`  
- No sensitive data is exposed  

---

## 🎯 Key Concepts Implemented

- Multi-Agent Architecture  
- Task Routing (LangGraph)  
- LLM-based Classification  
- Database Integration  
- Streamlit UI  
- Logging & Evaluation  

---

## 🧠 Learning Outcome

This project demonstrates:

- Designing multi-agent AI systems  
- Integrating AI with real databases  
- Building interactive AI dashboards  

---

## 👨‍💻 Author

Toms Johnson  
BCA Student | Cybersecurity Enthusiast | AI Developer  

---

## ⭐ Future Improvements

- Real banking API integration  
- Authentication system  
- Advanced analytics dashboard  
- Cloud deployment  

---

⭐ If you like this project, consider giving it a star!