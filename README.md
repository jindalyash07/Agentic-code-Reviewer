# 🧠 Agentic Code Reviewer

An AI-powered **code review and debugging agent** built with **LangGraph** and **OpenAI GPT-4o-mini**.  
It analyzes Python code, identifies logic bugs, proposes fixes, and applies corrections **with your approval**.

---

## 🚀 Features
- 🔍 Loads and analyzes Python files.
- 🧩 Detects syntax and logic issues.
- 🧠 Suggests AI-generated code fixes.
- ⚖️ Shows a unified diff for review.
- ✅ Applies fixes only when approved by the user.
- 💾 Saves corrected versions separately (non-destructive).

---

## 🧰 Tech Stack
- **LangGraph** – for building stateful AI workflows  
- **LangChain Core** – for tool binding and message passing  
- **OpenAI GPT-4o-mini** – for reasoning and code understanding  
- **Python 3.10+**

---

## 📦 Setup

```bash
git clone https://github.com/<your-username>/Agentic-Code-Reviewer.git
cd Agentic-Code-Reviewer
pip install -r requirements.txt
cp .env.example .env
# Add your OPENAI_API_KEY in .env
