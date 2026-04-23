# 📧 Email Watcher AI

> **An Intelligent Inbox Monitor powered by GPT-4o, LangChain, and Streamlit**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io)
[![OpenAI](https://img.shields.io/badge/GPT--4o-OpenAI-412991?style=flat&logo=openai&logoColor=white)](https://openai.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat)](LICENSE)

---

## 🎯 Overview

Email Watcher AI is a **Generative AI powered Email Intelligence System** that connects to any IMAP inbox and monitors incoming emails in real-time. Every new email is automatically analysed by GPT-4o — extracting priority, sentiment, category, keywords, suggested actions, and AI-generated reply drafts.

Auto-reply rules fire instantly when matching senders are detected, and voice alerts with desktop notifications keep you informed even when the window is minimized.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📬 **Real-time Monitoring** | Connects via IMAP, polls every 30s–5min, runs 24/7 |
| 🧠 **Email Intelligence** | GPT-4o analyses subject, sender, and full body |
| 🏷️ **Smart Categorisation** | Auto-classifies: Important, Newsletter, Spam, Meeting, Finance, Social, Support |
| 🎯 **Priority Detection** | High / Medium / Low based on urgency and content |
| 💬 **Sentiment Analysis** | Positive / Neutral / Negative / Urgent tone detection |
| 📝 **AI Summary** | 1–2 sentence plain-English summary per email |
| ⚡ **Suggested Action** | One-line recommended action per email |
| 🔑 **Keyword Extraction** | Up to 5 key topics extracted per email |
| ✍️ **Reply Draft** | Professional reply auto-generated and ready to copy |
| ↩️ **Auto-Reply Rules** | Define sender patterns — system sends SMTP replies automatically |
| 🔔 **Voice Alerts** | Browser announces new emails aloud via Web Speech API |
| 📲 **Desktop Notifications** | Push notifications work even when browser is minimized |
| 🎊 **Animations** | Confetti burst, screen flash, ripple rings on new email |
| 📊 **Live Dashboard** | Real-time stats: Total, High Priority, Important, Positive, Auto-replied |
| 🌙 **24/7 Operation** | Runs continuously via Python loop, independent of browser state |
| ⬇️ **Export** | Download AI reply drafts as `.txt` files |

---

## 🛠️ Tech Stack

```
Frontend     →  Streamlit (Python)
AI Model     →  OpenAI GPT-4o
AI Pipeline  →  LangChain LCEL (PromptTemplate → GPT-4o → JSON Output Parser)
Email In     →  IMAP (imaplib) — Gmail, Outlook, Yahoo
Email Out    →  SMTP (smtplib) — Auto-reply
Voice        →  Browser Web Speech API
Notifications→  Web Notifications API
```

---

## 📁 Project Structure

```
Email_watcher/
├── email_watcher_streamlit.py   # Main Streamlit application
├── smtp_test.py                 # SMTP connection test utility
├── .env                         # Environment variables (not committed)
├── .env.example                 # Template for environment variables
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/email-watcher-ai.git
cd email-watcher-ai
```

### 2. Create virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# OpenAI
OPENAI_API_KEY=sk-proj-...

# Gmail IMAP (incoming)
EMAIL_ADDRESS=you@gmail.com
EMAIL_PASSWORD=your-16-char-app-password
IMAP_SERVER=imap.gmail.com

# Gmail SMTP (outgoing / auto-reply)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# Polling interval in seconds
CHECK_INTERVAL=30
```

### 5. Gmail App Password setup

> ⚠️ Gmail requires an **App Password** — your login password will NOT work.

1. Go to [myaccount.google.com](https://myaccount.google.com)
2. **Security** → **2-Step Verification** → enable it
3. **Security** → **App Passwords**
4. Choose **Mail** + **Windows Computer** → **Generate**
5. Copy the 16-character password (remove spaces) into `.env`

### 6. Test SMTP connection

```bash
python smtp_test.py
```

Expected output:
```
✓ Connected
✓ TLS established
✓ Authenticated
✓ Email sent!
✅ SUCCESS
```

### 7. Run the app

```bash
streamlit run email_watcher_streamlit.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🚀 How to Use

### Monitor Tab
1. Enter your email credentials
2. Choose check interval (30s / 1min / 2min / 5min)
3. Click **▶ Start 24/7 Monitoring**
4. The app polls your inbox continuously until you click Stop

### Auto-Reply Rules Tab
1. Enter a sender email (full or partial — `gmail.com` matches all Gmail senders)
2. Enter reply subject and body
3. Click **➕ Add rule**
4. Click **🧪 Test SMTP** to verify your credentials work
5. Use **📨 Send test reply** to test each rule manually

### Inbox Tab
- New emails appear automatically with AI analysis
- Click **Open →** to view full AI breakdown
- Filter by All / High Priority / Spam / Important / Auto-replied

### Paste & Analyze Tab
- Paste any email manually for instant AI analysis without inbox connection

---

## 🧠 LangChain Pipeline

```
Email Content
     │
     ▼
PromptTemplate
(Structured JSON schema prompt)
     │
     ▼
GPT-4o (gpt-4o)
response_format: json_object
     │
     ▼
JSON Output Parser
     │
     ▼
┌────────────────────────────────┐
│  summary      │  priority      │
│  category     │  sentiment     │
│  action       │  keywords      │
│  reply_draft  │                │
└────────────────────────────────┘
```

---

## 📸 Screenshots

> Add screenshots of your running app here.

| Inbox Dashboard | Monitor Tab | Auto-Reply Rules |
|---|---|---|
| *(screenshot)* | *(screenshot)* | *(screenshot)* |

---

## 📦 Requirements

```
streamlit>=1.35.0
openai>=1.30.0
python-dotenv>=1.0.0
```

Install with:
```bash
pip install streamlit openai python-dotenv
```

---

## 🔐 Security Notes

- Never commit your `.env` file — it is listed in `.gitignore`
- Use Gmail App Passwords, never your actual Google password
- The `.env.example` file shows required variable names with placeholder values

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -m 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Dennis Rajan**
- GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- Email: dennraj1505@gmail.com

---

## 🙏 Acknowledgements

- [OpenAI](https://openai.com) — GPT-4o API
- [Streamlit](https://streamlit.io) — Web app framework
- [LangChain](https://langchain.com) — AI pipeline orchestration
