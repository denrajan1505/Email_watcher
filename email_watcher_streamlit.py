"""
Gen AI Email Watcher — Premium Edition
pip install streamlit openai python-dotenv
streamlit run email_watcher_streamlit.py

.env:
    OPENAI_API_KEY=sk-proj-...
    EMAIL_ADDRESS=you@gmail.com
    EMAIL_PASSWORD=your-app-password
    IMAP_SERVER=imap.gmail.com
    SMTP_SERVER=smtp.gmail.com
    SMTP_PORT=587
"""

import html, imaplib, email as email_lib, json, os, re, smtplib, time, threading
from datetime import datetime
from email.header import decode_header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(dotenv_path=Path(__file__).parent / ".env")
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

st.set_page_config(page_title="Email Watcher AI", page_icon="✉", layout="wide",
                   initial_sidebar_state="collapsed")

# ══════════════════════════════════════════════════════════════════════════════
# PREMIUM CSS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
*,*::before,*::after{box-sizing:border-box;}
html,body,[data-testid="stAppViewContainer"]{background:#0b0f1a!important;font-family:'Inter',sans-serif;color:#f1f5f9;}
[data-testid="stHeader"]{background:transparent!important;}
.block-container{padding:0!important;max-width:100%!important;}
#MainMenu,footer,header{visibility:hidden;}
section[data-testid="stSidebar"]{display:none!important;}

/* ── App shell ── */
.app-shell{min-height:100vh;background:#070a12;}

/* ── Top navbar ── */
.navbar{
  display:flex;align-items:center;justify-content:space-between;
  padding:14px 28px;
  background:rgba(11,15,26,.98);
  border-bottom:1px solid rgba(255,255,255,.12);
  backdrop-filter:blur(20px);
  position:sticky;top:0;z-index:100;
}
.navbar::after{
  content:'';position:absolute;bottom:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,#3b82f6,#8b5cf6,#06b6d4,transparent);
  animation:navline 4s linear infinite;background-size:300% 100%;
}
@keyframes navline{0%{background-position:200% 0}100%{background-position:-200% 0}}
.brand{display:flex;align-items:center;gap:12px;}
.brand-orb{
  width:40px;height:40px;border-radius:12px;
  background:linear-gradient(135deg,#3b82f6,#8b5cf6);
  display:flex;align-items:center;justify-content:center;
  font-size:18px;position:relative;
  box-shadow:0 0 20px rgba(59,130,246,.5),0 0 40px rgba(59,130,246,.2);
  animation:orbpulse 3s ease-in-out infinite;
}
@keyframes orbpulse{0%,100%{box-shadow:0 0 20px rgba(59,130,246,.5),0 0 40px rgba(59,130,246,.2)}50%{box-shadow:0 0 30px rgba(139,92,246,.7),0 0 60px rgba(139,92,246,.3)}}
.brand-name{font-size:17px;font-weight:700;color:#f1f5f9;letter-spacing:-.3px;}
.brand-tag{font-size:11px;color:#64748b;font-family:'JetBrains Mono',monospace;}
.status-pill{
  display:flex;align-items:center;gap:8px;padding:7px 16px;
  border-radius:20px;border:1px solid rgba(255,255,255,.15);
  background:rgba(255,255,255,.06);font-size:12px;color:#94a3b8;
  transition:all .3s;
}
.status-pill.active{
  border-color:rgba(34,197,94,.4);background:rgba(34,197,94,.08);color:#4ade80;
  box-shadow:0 0 15px rgba(34,197,94,.2);
}
.sdot{width:8px;height:8px;border-radius:50%;}
.sdot.on{background:#22c55e;animation:sdotpulse 1.5s ease-in-out infinite;}
.sdot.off{background:#ef4444;}
@keyframes sdotpulse{0%,100%{box-shadow:0 0 0 0 rgba(34,197,94,.6)}70%{box-shadow:0 0 0 8px rgba(34,197,94,0)}}

/* ── Main content ── */
.main-pad{padding:24px 28px;}

/* ── Stats grid ── */
.stats-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-bottom:24px;}
.stat-card{
  background:rgba(15,20,35,.9);
  border:1px solid rgba(255,255,255,.12);
  border-radius:16px;padding:20px;
  position:relative;overflow:hidden;cursor:default;
  transition:transform .2s,border-color .3s,box-shadow .3s;
  animation:fadeUp .5s ease both;
}
.stat-card:nth-child(1){animation-delay:.05s}
.stat-card:nth-child(2){animation-delay:.1s}
.stat-card:nth-child(3){animation-delay:.15s}
.stat-card:nth-child(4){animation-delay:.2s}
.stat-card:nth-child(5){animation-delay:.25s}
@keyframes fadeUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
.stat-card:hover{transform:translateY(-3px);box-shadow:0 12px 40px rgba(0,0,0,.4);}
.stat-card::before{
  content:'';position:absolute;top:0;left:0;right:0;height:2px;border-radius:16px 16px 0 0;
}
.stat-card.c1::before{background:linear-gradient(90deg,#3b82f6,#60a5fa);}
.stat-card.c1:hover{border-color:#3b82f6;box-shadow:0 12px 40px rgba(59,130,246,.2);}
.stat-card.c2::before{background:linear-gradient(90deg,#ef4444,#f87171);}
.stat-card.c2:hover{border-color:#ef4444;box-shadow:0 12px 40px rgba(239,68,68,.2);}
.stat-card.c3::before{background:linear-gradient(90deg,#f59e0b,#fbbf24);}
.stat-card.c3:hover{border-color:#f59e0b;box-shadow:0 12px 40px rgba(245,158,11,.2);}
.stat-card.c4::before{background:linear-gradient(90deg,#22c55e,#4ade80);}
.stat-card.c4:hover{border-color:#22c55e;box-shadow:0 12px 40px rgba(34,197,94,.2);}
.stat-card.c5::before{background:linear-gradient(90deg,#8b5cf6,#c084fc);}
.stat-card.c5:hover{border-color:#8b5cf6;box-shadow:0 12px 40px rgba(139,92,246,.2);}
.stat-num{font-size:32px;font-weight:800;color:#ffffff;line-height:1;font-variant-numeric:tabular-nums;}
.stat-lbl{font-size:11px;color:#94a3b8;text-transform:uppercase;letter-spacing:.07em;margin-top:5px;}
.stat-icon{position:absolute;right:16px;top:50%;transform:translateY(-50%);font-size:24px;opacity:.15;}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"]{
  background:rgba(13,17,23,.6)!important;border-radius:14px!important;
  padding:5px!important;border:1px solid rgba(255,255,255,.06)!important;gap:3px!important;
  backdrop-filter:blur(10px);
}
.stTabs [data-baseweb="tab"]{
  background:transparent!important;color:#475569!important;
  border-radius:10px!important;font-size:13px!important;font-weight:500!important;
  padding:9px 20px!important;border:none!important;transition:all .2s!important;
}
.stTabs [data-baseweb="tab"]:hover{color:#94a3b8!important;background:rgba(255,255,255,.04)!important;}
.stTabs [aria-selected="true"]{
  background:rgba(59,130,246,.25)!important;color:#93c5fd!important;
  border:1px solid rgba(59,130,246,.5)!important;
  box-shadow:0 0 20px rgba(59,130,246,.2)!important;
}
.stTabs [data-baseweb="tab-highlight"]{display:none!important;}
.stTabs [data-baseweb="tab-border"]{display:none!important;}

/* ── Email list ── */
.email-card{
  background:rgba(15,22,40,.85);border:1px solid rgba(255,255,255,.1);
  border-radius:12px;padding:14px 16px;margin-bottom:10px;cursor:pointer;
  transition:all .25s;position:relative;overflow:hidden;
}
.email-card::before{
  content:'';position:absolute;left:0;top:0;bottom:0;width:3px;border-radius:3px 0 0 3px;
  background:transparent;transition:background .25s;
}
.email-card:hover{border-color:rgba(59,130,246,.6);background:rgba(59,130,246,.12);transform:translateX(3px);}
.email-card:hover::before{background:#3b82f6;}
.email-card.sel{border-color:rgba(59,130,246,.7);background:rgba(59,130,246,.15);}
.email-card.sel::before{background:#3b82f6;}
.email-card.is-new{
  animation:cardSlide .6s cubic-bezier(.34,1.56,.64,1) both,
            cardGlow 1.5s ease-in-out .6s 3;
}
@keyframes cardSlide{
  0%{opacity:0;transform:translateX(-40px) scale(.97);}
  60%{transform:translateX(5px) scale(1.01);}
  100%{opacity:1;transform:translateX(0) scale(1);}
}
@keyframes cardGlow{
  0%,100%{box-shadow:0 0 0 0 rgba(59,130,246,0);}
  50%{box-shadow:0 0 25px rgba(59,130,246,.5),0 0 50px rgba(139,92,246,.2);}
}
.ec-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;}
.ec-from{font-size:13px;font-weight:600;color:#ffffff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:180px;}
.ec-time{font-size:10px;color:#64748b;font-family:'JetBrains Mono',monospace;flex-shrink:0;}
.ec-subj{font-size:11px;color:#94a3b8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:7px;}

/* ── Badges ── */
.badge{display:inline-block;padding:2px 9px;border-radius:20px;font-size:9px;font-weight:700;
  margin-right:4px;letter-spacing:.06em;text-transform:uppercase;}
.bH{background:rgba(239,68,68,.15);color:#f87171;border:1px solid rgba(239,68,68,.3);}
.bM{background:rgba(245,158,11,.15);color:#fbbf24;border:1px solid rgba(245,158,11,.3);}
.bL{background:rgba(34,197,94,.15);color:#4ade80;border:1px solid rgba(34,197,94,.3);}
.bP{background:rgba(34,197,94,.15);color:#4ade80;border:1px solid rgba(34,197,94,.3);}
.bN{background:rgba(239,68,68,.15);color:#f87171;border:1px solid rgba(239,68,68,.3);}
.bU{background:rgba(139,92,246,.15);color:#c084fc;border:1px solid rgba(139,92,246,.3);}
.bX{background:rgba(100,116,139,.12);color:#64748b;border:1px solid rgba(100,116,139,.2);}
.bC{background:rgba(59,130,246,.15);color:#60a5fa;border:1px solid rgba(59,130,246,.3);}
.bR{background:rgba(20,184,166,.15);color:#2dd4bf;border:1px solid rgba(20,184,166,.3);}

/* ── Detail panel ── */
.detail-panel{
  background:rgba(15,22,40,.9);border:1px solid rgba(255,255,255,.12);
  border-radius:16px;padding:24px;animation:panelIn .4s cubic-bezier(.34,1.56,.64,1);
}
@keyframes panelIn{from{opacity:0;transform:scale(.97) translateY(8px)}to{opacity:1;transform:scale(1) translateY(0)}}
.dp-subject{font-size:20px;font-weight:700;color:#ffffff;line-height:1.3;margin-bottom:6px;}
.dp-from{font-size:12px;color:#7dd3fc;margin-bottom:14px;}
.sec-label{
  font-size:9px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;
  color:#64748b;margin:18px 0 8px;display:flex;align-items:center;gap:10px;
}
.sec-label::after{content:'';flex:1;height:1px;background:rgba(255,255,255,.1);}
.info-card{
  background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);
  border-radius:10px;padding:14px 16px;font-size:13px;line-height:1.75;color:#cbd5e1;
}
.action-card{
  background:rgba(59,130,246,.12);border:1px solid rgba(59,130,246,.35);
  border-left:3px solid #60a5fa;border-radius:10px;padding:13px 16px;
  font-size:13px;color:#bfdbfe;display:flex;gap:10px;align-items:flex-start;
}
.kchip{
  display:inline-block;background:rgba(139,92,246,.2);border:1px solid rgba(139,92,246,.4);
  border-radius:6px;padding:4px 11px;font-size:11px;color:#a78bfa;margin:3px;
  transition:all .2s;
}
.kchip:hover{background:rgba(139,92,246,.2);transform:translateY(-1px);}

/* ── New mail banner ── */
.new-banner{
  display:flex;align-items:center;gap:16px;
  background:linear-gradient(135deg,rgba(59,130,246,.2),rgba(139,92,246,.2));
  border:1px solid rgba(59,130,246,.5);border-radius:14px;
  padding:16px 20px;margin-bottom:20px;
  animation:bannerIn .6s cubic-bezier(.34,1.56,.64,1);
  position:relative;overflow:hidden;
}
.new-banner::before{
  content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,#3b82f6,#8b5cf6,transparent);
}
.nb-icon{
  width:44px;height:44px;border-radius:12px;flex-shrink:0;
  background:linear-gradient(135deg,#3b82f6,#8b5cf6);
  display:flex;align-items:center;justify-content:center;font-size:20px;
  animation:iconPop .5s cubic-bezier(.34,1.56,.64,1) .15s both;
  box-shadow:0 0 20px rgba(59,130,246,.4);
}
@keyframes iconPop{from{transform:scale(0) rotate(-45deg)}to{transform:scale(1) rotate(0)}}
@keyframes bannerIn{from{opacity:0;transform:translateY(-20px)}to{opacity:1;transform:translateY(0)}}
.nb-title{font-size:15px;font-weight:700;color:#ffffff;}
.nb-sub{font-size:12px;color:#94a3b8;margin-top:3px;}

/* ── Monitor status card ── */
.mon-live{
  background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.35);
  border-radius:16px;padding:24px;margin-bottom:20px;
  animation:fadeUp .4s ease;
}
.mon-live-header{display:flex;align-items:center;gap:10px;margin-bottom:18px;}
.mon-live-title{font-size:15px;font-weight:700;color:#4ade80;}
.mon-metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:16px;}
.mon-metric{
  background:rgba(10,14,25,.9);border:1px solid rgba(255,255,255,.12);
  border-radius:10px;padding:14px 16px;
}
.mon-metric-lbl{font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:.08em;margin-bottom:4px;}
.mon-metric-val{font-size:24px;font-weight:800;font-family:'JetBrains Mono',monospace;}
.mon-metric-val.green{color:#4ade80;}
.mon-metric-val.blue{color:#60a5fa;}
.mon-metric-val.white{color:#f1f5f9;font-size:18px;}
.mon-footer{font-size:12px;color:#64748b;}
.mon-footer strong{color:#94a3b8;}

/* ── Settings form ── */
.settings-card{
  background:rgba(15,22,40,.9);border:1px solid rgba(255,255,255,.12);
  border-radius:16px;padding:24px;margin-bottom:20px;
}

/* ── Rule card ── */
.rule-card{
  background:rgba(15,22,40,.9);border:1px solid rgba(255,255,255,.12);
  border-radius:12px;padding:16px 18px;margin-bottom:10px;
  transition:border-color .2s;
}
.rule-card:hover{border-color:rgba(59,130,246,.3);}
.rlabel{font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:.07em;margin-bottom:3px;}
.rvalue{font-size:13px;color:#e2e8f0;}

/* ── Empty state ── */
.empty-state{text-align:center;padding:70px 20px;color:#334155;}
.empty-icon{font-size:52px;margin-bottom:14px;opacity:.5;}
.empty-text{font-size:14px;color:#64748b;}

/* ── Form elements ── */
.stTextInput input,.stTextArea textarea,.stNumberInput input,.stSelectbox>div>div{
  background:rgba(15,22,40,.9)!important;border:1px solid rgba(255,255,255,.15)!important;
  color:#f1f5f9!important;border-radius:10px!important;font-family:'Inter',sans-serif!important;
  transition:border-color .2s,box-shadow .2s!important;
}
.stTextInput input:focus,.stTextArea textarea:focus{
  border-color:rgba(59,130,246,.5)!important;
  box-shadow:0 0 0 3px rgba(59,130,246,.1)!important;
}
.stTextArea textarea{font-family:'JetBrains Mono',monospace!important;font-size:12px!important;}
label{color:#94a3b8!important;font-size:12px!important;}

/* ── Buttons — explicit overrides for all button states ── */
button,
.stButton>button,
[data-testid="baseButton-secondary"],
[data-testid="baseButton-primary"],
[data-testid="stBaseButton-secondary"],
[data-testid="stBaseButton-primary"] {
  background:#1e2d40!important;
  color:#93c5fd!important;
  border:1px solid #2a3f5a!important;
  border-radius:10px!important;
  font-weight:600!important;font-size:13px!important;
  transition:all .2s!important;
  font-family:'Inter',sans-serif!important;
}
button:hover,
.stButton>button:hover,
[data-testid="baseButton-secondary"]:hover,
[data-testid="stBaseButton-secondary"]:hover {
  background:#1d4ed8!important;color:#fff!important;
  border-color:#3b82f6!important;
  box-shadow:0 4px 20px rgba(59,130,246,.3)!important;
  transform:translateY(-1px)!important;
}
[data-testid="baseButton-primary"],
[data-testid="stBaseButton-primary"],
.stButton>button[kind="primary"] {
  background:linear-gradient(135deg,#1d4ed8,#7c3aed)!important;
  color:#fff!important;border:none!important;
  box-shadow:0 4px 20px rgba(59,130,246,.4)!important;
}
[data-testid="baseButton-primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
.stButton>button[kind="primary"]:hover {
  background:linear-gradient(135deg,#2563eb,#8b5cf6)!important;
  box-shadow:0 6px 30px rgba(59,130,246,.6)!important;
  transform:translateY(-2px)!important;
}
div[data-testid="stFormSubmitButton"]>button {
  background:linear-gradient(135deg,#1d4ed8,#7c3aed)!important;
  color:#fff!important;border:none!important;
  box-shadow:0 4px 20px rgba(59,130,246,.3)!important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar{width:4px;height:4px;}
::-webkit-scrollbar-track{background:transparent;}
::-webkit-scrollbar-thumb{background:rgba(255,255,255,.15);border-radius:4px;}
::-webkit-scrollbar-thumb:hover{background:rgba(59,130,246,.5);}

/* ── Streamlit info box override ── */
[data-testid="stAlert"]{background:rgba(59,130,246,.1)!important;border:1px solid rgba(59,130,246,.3)!important;border-radius:10px!important;color:#bfdbfe!important;}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# VOICE — self-contained HTML component (only way that reliably works)
# ══════════════════════════════════════════════════════════════════════════════
def prime_voice():
    """Renders once on load — warms up speech API and requests notification permission."""
    st.components.v1.html("""<!DOCTYPE html><html><body>
<script>
(function(){
  if(window.speechSynthesis) window.speechSynthesis.getVoices();
  if('Notification' in window && Notification.permission==='default')
    Notification.requestPermission();
})();
</script></body></html>""", height=0)


def speak_alert(sender: str, subject: str):
    """
    Renders a self-contained HTML page inside an iframe.
    Speaks directly using the iframe's own speechSynthesis context.
    This is the ONLY approach that works reliably in Streamlit.
    """
    # Sanitize — only alphanumeric + safe punctuation
    s = re.sub(r"[^a-zA-Z0-9 @.,!?'-]", " ", sender)[:50].strip()
    q = re.sub(r"[^a-zA-Z0-9 @.,!?'-]", " ", subject)[:70].strip()
    s = s.replace("'", " ").replace('"', " ")
    q = q.replace("'", " ").replace('"', " ")

    st.components.v1.html(f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;background:transparent;">
<script>
(function() {{
  var sender  = "{s}";
  var subject = "{q}";
  var spokenKey = 'ew_last_spoken';

  // De-duplicate: don't speak same email twice in a row
  var lastSpoken = sessionStorage.getItem(spokenKey) || '';
  var thisMsg = sender + '||' + subject;
  if (lastSpoken === thisMsg) return;
  sessionStorage.setItem(spokenKey, thisMsg);

  // ── VOICE ──────────────────────────────────────────────────────────────
  function doSpeak() {{
    try {{
      if (!window.speechSynthesis) return;
      window.speechSynthesis.cancel();
      var msg = new SpeechSynthesisUtterance(
        'Attention. New email received from ' + sender + '. Subject: ' + subject
      );
      msg.lang   = 'en-US';
      msg.rate   = 0.9;
      msg.pitch  = 1.05;
      msg.volume = 1.0;

      // Pick best English voice available
      var voices = window.speechSynthesis.getVoices();
      var pick = voices.find(function(v) {{
        return v.lang === 'en-US' && v.localService;
      }}) || voices.find(function(v) {{
        return v.lang === 'en-US';
      }}) || voices.find(function(v) {{
        return /^en/i.test(v.lang);
      }});
      if (pick) msg.voice = pick;

      window.speechSynthesis.speak(msg);
    }} catch(e) {{
      console.error('Speech error:', e);
    }}
  }}

  // Voices load asynchronously — handle both cases
  var voices = window.speechSynthesis ? window.speechSynthesis.getVoices() : [];
  if (voices && voices.length > 0) {{
    doSpeak();
  }} else if (window.speechSynthesis) {{
    window.speechSynthesis.addEventListener('voiceschanged', function onVC() {{
      window.speechSynthesis.removeEventListener('voiceschanged', onVC);
      doSpeak();
    }});
    // Hard fallback after 1 second regardless
    setTimeout(doSpeak, 1000);
  }}

  // ── DESKTOP NOTIFICATION ────────────────────────────────────────────────
  function showNotification() {{
    try {{
      var n = new Notification('📬 New Email', {{
        body: 'From: ' + sender + '\\nSubject: ' + subject,
        requireInteraction: true,
        tag: 'email-watcher',
        silent: false
      }});
      n.onclick = function() {{ window.focus(); n.close(); }};
      setTimeout(function() {{ try {{ n.close(); }} catch(e) {{}} }}, 12000);
    }} catch(e) {{ console.warn('Notification error:', e); }}
  }}

  if ('Notification' in window) {{
    if (Notification.permission === 'granted') {{
      showNotification();
    }} else if (Notification.permission === 'default') {{
      Notification.requestPermission().then(function(p) {{
        if (p === 'granted') showNotification();
      }});
    }}
  }}

  // ── VISUAL EFFECTS on parent window ─────────────────────────────────────
  setTimeout(function() {{
    var W = window.parent;
    if (!W || W === window) return;

    // Confetti
    try {{
      var D = W.document;
      var cv = D.getElementById('ew-confetti');
      if (!cv) {{
        cv = D.createElement('canvas');
        cv.id = 'ew-confetti';
        cv.style.cssText = 'position:fixed;top:0;left:0;width:100vw;height:100vh;pointer-events:none;z-index:99999;';
        D.body.appendChild(cv);
      }}
      var ctx = cv.getContext('2d');
      cv.width = W.innerWidth; cv.height = W.innerHeight;
      var colors = ['#3b82f6','#8b5cf6','#06b6d4','#22c55e','#f59e0b','#ef4444','#ec4899','#14b8a6'];
      var particles = [];
      for (var i = 0; i < 250; i++) {{
        particles.push({{
          x: Math.random() * cv.width, y: -20 - Math.random() * 150,
          sz: 4 + Math.random() * 10,
          col: colors[Math.floor(Math.random() * colors.length)],
          shape: i % 3,
          rot: Math.random() * 360, vx: (Math.random() - .5) * 7,
          vy: 1 + Math.random() * 6, vr: (Math.random() - .5) * 14,
          wb: Math.random() * Math.PI * 2, a: 1
        }});
      }}
      function drawStar(c,x,y,r){{
        c.beginPath();
        for(var k=0;k<5;k++){{
          var ang=(k*4*Math.PI/5)-Math.PI/2;
          k===0?c.moveTo(x+r*Math.cos(ang),y+r*Math.sin(ang)):c.lineTo(x+r*Math.cos(ang),y+r*Math.sin(ang));
        }}
        c.closePath(); c.fill();
      }}
      var raf;
      function drawFrame() {{
        ctx.clearRect(0,0,cv.width,cv.height);
        var alive = false;
        particles.forEach(function(p) {{
          p.wb += .05; p.x += p.vx + Math.sin(p.wb) * .8;
          p.y += p.vy; p.rot += p.vr; p.vy += .13;
          if (p.y > cv.height * .78) p.a -= .02;
          if (p.a <= 0) return;
          alive = true;
          ctx.save(); ctx.globalAlpha = Math.max(0, p.a); ctx.fillStyle = p.col;
          ctx.translate(p.x, p.y); ctx.rotate(p.rot * Math.PI / 180);
          if (p.shape === 0) {{ ctx.fillRect(-p.sz/2, -p.sz/4, p.sz, p.sz/2); }}
          else if (p.shape === 1) {{ ctx.beginPath(); ctx.arc(0,0,p.sz/2,0,Math.PI*2); ctx.fill(); }}
          else {{ drawStar(ctx, 0, 0, p.sz/2); }}
          ctx.restore();
        }});
        if (alive) {{ raf = requestAnimationFrame(drawFrame); }}
        else {{ ctx.clearRect(0,0,cv.width,cv.height); }}
      }}
      if (raf) cancelAnimationFrame(raf);
      drawFrame();
    }} catch(e) {{}}

    // Screen flash
    try {{
      var f = W.document.createElement('div');
      f.style.cssText = 'position:fixed;top:0;left:0;width:100vw;height:100vh;pointer-events:none;z-index:99998;background:linear-gradient(135deg,rgba(59,130,246,.15),rgba(139,92,246,.1));transition:opacity 1.2s ease;';
      W.document.body.appendChild(f);
      setTimeout(function(){{f.style.opacity='0';}}, 100);
      setTimeout(function(){{try{{f.remove();}}catch(e){{}}}}, 1400);
    }} catch(e) {{}}

    // Ripple rings (3 concentric)
    try {{
      [0,400,800].forEach(function(delay) {{
        setTimeout(function() {{
          var r = W.document.createElement('div');
          r.style.cssText = 'position:fixed;top:20px;right:20px;width:60px;height:60px;border-radius:50%;border:2px solid #3b82f6;pointer-events:none;z-index:99997;opacity:1;';
          W.document.body.appendChild(r);
          var sc=1, op=1;
          var ri=setInterval(function(){{
            sc+=.08; op-=.025;
            r.style.transform='scale('+sc+')'; r.style.opacity=op;
            if(op<=0){{clearInterval(ri);try{{r.remove();}}catch(e){{}}}}
          }}, 30);
        }}, delay);
      }});
    }} catch(e) {{}}

    // Tab title flash
    try {{
      var doc = W.document;
      var orig = doc.title;
      var on = true, blink = 0;
      var bi = setInterval(function() {{
        doc.title = on ? '📬 New Email!' : orig;
        on = !on; blink++;
        if (blink >= 12) {{ clearInterval(bi); doc.title = orig; }}
      }}, 800);
      W.addEventListener('focus', function stopBlink() {{
        clearInterval(bi); doc.title = orig;
        W.removeEventListener('focus', stopBlink);
      }}, {{once:true}});
    }} catch(e) {{}}
  }}, 200);
}})();
</script>
</body>
</html>
""", height=0)


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def clean(text: str) -> str:
    if not text: return ""
    t = re.sub(r'<style[^>]*>.*?</style>', ' ', str(text), flags=re.DOTALL|re.IGNORECASE)
    t = re.sub(r'<script[^>]*>.*?</script>', ' ', t, flags=re.DOTALL|re.IGNORECASE)
    t = re.sub(r'<[^>]*>', ' ', t)
    t = html.unescape(t)
    t = re.sub(r'[ \t]{2,}', ' ', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.replace('<','').replace('>','').strip()

def esc(text: str) -> str:
    return html.escape(clean(str(text or "")), quote=True)

def decode_str(val) -> str:
    if not val: return ""
    parts = decode_header(val)
    return " ".join(
        p.decode(enc or "utf-8", errors="replace") if isinstance(p, bytes) else str(p)
        for p, enc in parts
    )

def extract_body(msg) -> str:
    plain = htm = ""
    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            if "attachment" in str(part.get("Content-Disposition","")): continue
            cs = part.get_content_charset() or "utf-8"
            try:
                pl = part.get_payload(decode=True).decode(cs, errors="replace")
                if ct == "text/plain" and not plain: plain = pl
                elif ct == "text/html" and not htm: htm = pl
            except: pass
    else:
        cs = msg.get_content_charset() or "utf-8"
        try:
            raw = msg.get_payload(decode=True).decode(cs, errors="replace")
            if msg.get_content_type() == "text/html": htm = raw
            else: plain = raw
        except: pass
    return clean(plain if plain else htm)[:3000]

def extract_header(text: str, hdr: str) -> str:
    for line in text.splitlines():
        if line.lower().startswith(hdr.lower() + ":"):
            return line.split(":", 1)[1].strip()
    return ""

def pbadge(p):
    c = {"High":"bH","Medium":"bM","Low":"bL"}.get(p,"bX")
    return f'<span class="badge {c}">{html.escape(p)}</span>'
def sbadge(s):
    c = {"Positive":"bP","Negative":"bN","Urgent":"bU"}.get(s,"bX")
    return f'<span class="badge {c}">{html.escape(s)}</span>'
def cbadge(c):
    return f'<span class="badge bC">{html.escape(c)}</span>'


# ══════════════════════════════════════════════════════════════════════════════
# IMAP / SMTP
# ══════════════════════════════════════════════════════════════════════════════
def fetch_emails(email_addr, password, imap_server, seen_uids, first_run=False):
    results = []
    try:
        mail = imaplib.IMAP4_SSL(imap_server)
        mail.login(email_addr, password)
        mail.select("inbox")
        criterion = "ALL" if first_run else "UNSEEN"
        _, data = mail.search(None, criterion)
        uids = data[0].split()
        if first_run: uids = uids[-20:]
        for uid in uids:
            uid_str = uid.decode()
            if uid_str in seen_uids: continue
            _, md = mail.fetch(uid, "(RFC822)")
            msg = email_lib.message_from_bytes(md[0][1])
            raw_from = decode_str(msg.get("From",""))
            results.append({
                "uid":     uid_str,
                "from":    clean(raw_from),       # cleaned for display
                "raw_from": raw_from,              # raw for email extraction
                "subject": clean(decode_str(msg.get("Subject","(no subject)"))),
                "body":    extract_body(msg),
                "time":    datetime.now().strftime("%H:%M"),
            })
        mail.logout()
    except Exception as ex:
        st.session_state["monitor_error"] = str(ex)
    return results

def extract_email_addr(full_from: str) -> str:
    """Extract plain email address from 'Name <email@domain.com>' format."""
    m = re.search(r'<([^>]+)>', full_from)
    if m: return m.group(1).strip()
    return full_from.strip()

def send_reply(from_addr, password, smtp_server, smtp_port, to_addr, subject, body):
    """
    Send SMTP reply. Returns True on success, or a detailed error string.
    Handles Gmail App Password authentication correctly.
    """
    if not from_addr or not password:
        return "Missing credentials — set email and app password in Monitor tab"
    if not to_addr:
        return "Missing recipient email address"

    try:
        # Extract clean email address for To field
        clean_to = extract_email_addr(to_addr)

        # Build email message
        msg = MIMEMultipart()
        msg["From"]    = from_addr
        msg["To"]      = clean_to
        msg["Subject"] = subject
        msg["X-Mailer"] = "EmailWatcherAI"
        msg.attach(MIMEText(body, "plain", "utf-8"))

        smtp_port = int(smtp_port)

        # Try STARTTLS on port 587 first (Gmail standard)
        if smtp_port == 587:
            with smtplib.SMTP(smtp_server, 587, timeout=15) as s:
                s.ehlo()
                s.starttls()
                s.ehlo()
                s.login(from_addr, password)
                s.sendmail(from_addr, [clean_to], msg.as_string())
        # Try SSL on port 465
        elif smtp_port == 465:
            import ssl
            ctx = ssl.create_default_context()
            with smtplib.SMTP_SSL(smtp_server, 465, context=ctx, timeout=15) as s:
                s.ehlo()
                s.login(from_addr, password)
                s.sendmail(from_addr, [clean_to], msg.as_string())
        else:
            with smtplib.SMTP(smtp_server, smtp_port, timeout=15) as s:
                s.ehlo()
                try:
                    s.starttls(); s.ehlo()
                except Exception:
                    pass
                s.login(from_addr, password)
                s.sendmail(from_addr, [clean_to], msg.as_string())

        return True

    except smtplib.SMTPAuthenticationError as ex:
        return (f"Authentication failed. "
                f"For Gmail: use an App Password (not your login password). "
                f"Go to myaccount.google.com → Security → App Passwords. "
                f"Details: {ex}")
    except smtplib.SMTPRecipientsRefused as ex:
        return f"Recipient refused: {clean_to} — {ex}"
    except smtplib.SMTPSenderRefused as ex:
        return f"Sender refused: {from_addr} — {ex}"
    except smtplib.SMTPConnectError as ex:
        return f"Cannot connect to {smtp_server}:{smtp_port} — {ex}"
    except smtplib.SMTPException as ex:
        return f"SMTP error: {ex}"
    except OSError as ex:
        return f"Network error: {ex}"
    except Exception as ex:
        return f"Unexpected error: {type(ex).__name__}: {ex}"


# ══════════════════════════════════════════════════════════════════════════════
# GPT-4o
# ══════════════════════════════════════════════════════════════════════════════
PROMPT = """Analyze this email. Respond ONLY with valid JSON:
{"summary":"1-2 sentences","category":"Important|Newsletter|Spam|Meeting|Finance|Social|Support|Other",
"priority":"High|Medium|Low","sentiment":"Positive|Neutral|Negative|Urgent",
"action":"one sentence","keywords":["max 5"],"reply_draft":"reply or empty string"}"""

def analyze(text: str) -> dict:
    key = os.getenv("OPENAI_API_KEY","")
    if not key: return {}
    try:
        r = OpenAI(api_key=key).chat.completions.create(
            model="gpt-4o", max_tokens=700,
            response_format={"type":"json_object"},
            messages=[{"role":"system","content":PROMPT},{"role":"user","content":text}]
        )
        return json.loads(r.choices[0].message.content.strip())
    except: return {}

def process(em: dict) -> dict:
    ai = analyze(f"From: {em['from']}\nSubject: {em['subject']}\n\n{em['body']}")
    entry = {
        "id": int(time.time()*1000), "uid": em["uid"],
        "from": em["from"], "subject": em["subject"],
        "time": em["time"], "body": em["body"][:400],
        "summary":     clean(ai.get("summary","")),
        "category":    ai.get("category","Other"),
        "priority":    ai.get("priority","Low"),
        "sentiment":   ai.get("sentiment","Neutral"),
        "action":      clean(ai.get("action","")),
        "keywords":    [clean(k) for k in ai.get("keywords",[]) if k],
        "reply_draft": clean(ai.get("reply_draft","")),
        "auto_replied": False, "is_new": True,
    }
    # Use raw_from for reliable email extraction (clean() strips angle brackets)
    raw_from     = em.get("raw_from", em["from"])
    sender_email = extract_email_addr(raw_from).lower()
    sender_full  = em["from"].lower()
    # Also try extracting from display name
    sender_display = raw_from.lower()

    for rule in st.session_state.get("rules", []):
        rule_pattern = rule["sender"].lower().strip()
        # Match against both extracted email AND full "Name <email>" string
        if (rule_pattern in sender_email or
            rule_pattern in sender_full or
            rule_pattern in sender_display):
            # Get credentials — prefer session state, fall back to .env directly
            from_addr  = (st.session_state.get("cfg_email","") or
                          os.getenv("EMAIL_ADDRESS","")).strip()
            password   = (st.session_state.get("cfg_password","") or
                          os.getenv("EMAIL_PASSWORD","")).strip()
            smtp_srv   = (st.session_state.get("cfg_smtp","") or
                          os.getenv("SMTP_SERVER","smtp.gmail.com")).strip()
            smtp_port  = (st.session_state.get("cfg_port") or
                          int(os.getenv("SMTP_PORT","587")))

            # Use raw_from for To: field so extract_email_addr gets the <email> format
            to_field = em.get("raw_from", em["from"])
            res = send_reply(
                from_addr, password, smtp_srv, smtp_port,
                to_field, rule["subject"], rule["body"]
            )
            status_msg = "Sent ✓" if res is True else f"Failed: {res}"
            entry["auto_replied"] = True
            entry["auto_reply_status"] = status_msg
            rule["sent_count"] = rule.get("sent_count", 0) + 1
            # Log for debugging
            log_entry = {
                "time":    datetime.now().strftime("%H:%M:%S"),
                "to":      sender_email,
                "subject": rule["subject"],
                "status":  status_msg,
                "rule":    rule["sender"],
            }
            st.session_state.get("auto_reply_log", []).insert(0, log_entry)
            if "auto_reply_log" in st.session_state:
                st.session_state["auto_reply_log"] = st.session_state["auto_reply_log"][:20]
            break
    return entry


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
DEFS = {
    "emails":[], "selected":None, "seen_uids":set(),
    "monitoring":False, "rules":[], "last_check":None,
    "new_flag":None, "_last_poll":0, "_first_done":False,
    "_mon_start":0, "monitor_error":"",
    "auto_reply_log": [],
    "cfg_interval": 30,
}
for k,v in DEFS.items():
    if k not in st.session_state: st.session_state[k] = v

# Always refresh credentials from .env on every rerun so changes take effect immediately
_env_email    = os.getenv("EMAIL_ADDRESS","").strip()
_env_password = os.getenv("EMAIL_PASSWORD","").strip()
_env_imap     = os.getenv("IMAP_SERVER","imap.gmail.com").strip()
_env_smtp     = os.getenv("SMTP_SERVER","smtp.gmail.com").strip()
_env_port     = int(os.getenv("SMTP_PORT","587"))

# Only overwrite session state from env if not already set by user in UI
if not st.session_state.get("cfg_email"):     st.session_state["cfg_email"]     = _env_email
if not st.session_state.get("cfg_password"):  st.session_state["cfg_password"]  = _env_password
if not st.session_state.get("cfg_imap"):      st.session_state["cfg_imap"]      = _env_imap
if not st.session_state.get("cfg_smtp"):      st.session_state["cfg_smtp"]      = _env_smtp
if not st.session_state.get("cfg_port"):      st.session_state["cfg_port"]      = _env_port

# Always use env values if session has defaults/empty
if _env_email:    st.session_state["cfg_email"]    = _env_email
if _env_password: st.session_state["cfg_password"] = _env_password
if _env_smtp:     st.session_state["cfg_smtp"]     = _env_smtp
if _env_port:     st.session_state["cfg_port"]     = _env_port

emails = st.session_state.emails

# Prime voice + notification on every load
prime_voice()

# ══════════════════════════════════════════════════════════════════════════════
# NAVBAR
# ══════════════════════════════════════════════════════════════════════════════
is_on = st.session_state["monitoring"]
st.markdown(f"""
<div class="navbar">
  <div class="brand">
    <div class="brand-orb">✉</div>
    <div>
      <div class="brand-name">Email Watcher AI</div>
      <div class="brand-tag">gpt-4o · imap · voice · auto-reply</div>
    </div>
  </div>
  <div class="status-pill {'active' if is_on else ''}">
    <div class="sdot {'on' if is_on else 'off'}"></div>
    <span>{'Monitoring 24/7' if is_on else 'Monitoring off'}</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Stats ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="main-pad" style="padding-bottom:0;">
<div class="stats-grid">
  <div class="stat-card c1"><div class="stat-num" style="color:#60a5fa">{len(emails)}</div><div class="stat-lbl">Total analyzed</div><div class="stat-icon">📧</div></div>
  <div class="stat-card c2"><div class="stat-num">{sum(1 for x in emails if x.get('priority')=='High')}</div><div class="stat-lbl">High priority</div><div class="stat-icon">🔴</div></div>
  <div class="stat-card c3"><div class="stat-num">{sum(1 for x in emails if x.get('category')=='Important')}</div><div class="stat-lbl">Important</div><div class="stat-icon">⚡</div></div>
  <div class="stat-card c4"><div class="stat-num">{sum(1 for x in emails if x.get('sentiment')=='Positive')}</div><div class="stat-lbl">Positive</div><div class="stat-icon">✓</div></div>
  <div class="stat-card c5"><div class="stat-num">{sum(1 for x in emails if x.get('auto_replied'))}</div><div class="stat-lbl">Auto-replied</div><div class="stat-icon">↩</div></div>
</div>
</div>
""", unsafe_allow_html=True)

# ── Tabs ───────────────────────────────────────────────────────────────────────
t1, t2, t3, t4 = st.tabs(["📥  Inbox", "⚙️  Monitor", "📋  Auto-Reply Rules", "📝  Paste & Analyze"])


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — INBOX
# ══════════════════════════════════════════════════════════════════════════════
with t1:
    # New mail alert — persists until dismissed
    nf = st.session_state["new_flag"]
    if nf:
        fr = esc(nf.get("from",""))
        su = esc(nf.get("subject",""))
        col_banner, col_dismiss = st.columns([9,1])
        with col_banner:
            st.markdown(f"""
<div class="new-banner">
  <div class="nb-icon">📬</div>
  <div>
    <div class="nb-title">New email received!</div>
    <div class="nb-sub">{fr} &nbsp;·&nbsp; {su}</div>
  </div>
</div>""", unsafe_allow_html=True)
        with col_dismiss:
            if st.button("✕", key="dismiss_banner", help="Dismiss"):
                st.session_state["new_flag"] = None
                st.rerun()
        speak_alert(nf.get("from",""), nf.get("subject",""))

    lc, rc = st.columns([5,8], gap="large")

    with lc:
        fc, cc = st.columns([3,1])
        with fc:
            filt = st.selectbox("", ["All","High Priority","Spam","Auto-replied","Important"],
                                label_visibility="collapsed")
        with cc:
            if st.button("🗑", use_container_width=True, help="Clear all"):
                st.session_state.emails=[]; st.session_state.selected=None
                st.session_state.seen_uids=set(); st.rerun()

        filtered = emails
        if filt=="High Priority": filtered=[x for x in emails if x.get("priority")=="High"]
        elif filt=="Spam":        filtered=[x for x in emails if x.get("category")=="Spam"]
        elif filt=="Auto-replied":filtered=[x for x in emails if x.get("auto_replied")]
        elif filt=="Important":   filtered=[x for x in emails if x.get("category")=="Important"]

        if not filtered:
            st.markdown('<div class="empty-state"><div class="empty-icon">✉</div><div class="empty-text">No emails yet.<br>Start monitoring or paste one below.</div></div>',
                        unsafe_allow_html=True)
        else:
            for em in filtered:
                sel_cls = "sel" if st.session_state.selected==em["id"] else ""
                new_cls = "is-new" if em.get("is_new") else ""
                extra   = '<span class="badge bR">↩ replied</span>' if em.get("auto_replied") else ""
                st.markdown(f"""
<div class="email-card {sel_cls} {new_cls}">
  <div class="ec-top">
    <span class="ec-from">{esc(em.get('from',''))[:36]}</span>
    <span class="ec-time">{html.escape(str(em.get('time',''))[:5])}</span>
  </div>
  <div class="ec-subj">{esc(em.get('subject',''))[:55]}</div>
  <div>{pbadge(em.get('priority','Low'))}{cbadge(em.get('category','Other'))}{sbadge(em.get('sentiment','Neutral'))}{extra}</div>
</div>""", unsafe_allow_html=True)
                if st.button("Open →", key=f"o_{em['id']}", use_container_width=True):
                    st.session_state.selected=em["id"]; em["is_new"]=False; st.rerun()

    with rc:
        sel = next((x for x in emails if x["id"]==st.session_state.selected), None) if st.session_state.selected else None
        if not sel and emails: sel = emails[0]

        if sel:
            st.markdown(f"""
<div class="detail-panel">
  <div class="dp-subject">{esc(sel.get('subject','(no subject)'))}</div>
  <div class="dp-from" style="color:#7dd3fc;">From: {esc(sel.get('from','?'))} &nbsp;·&nbsp; {html.escape(str(sel.get('time','')))}
  {'&nbsp;·&nbsp; <span class="badge bR">↩ Auto-replied</span>' if sel.get('auto_replied') else ''}</div>
  <div>{pbadge(sel.get('priority','Low'))}{cbadge(sel.get('category','Other'))}{sbadge(sel.get('sentiment','Neutral'))}</div>
</div>""", unsafe_allow_html=True)

            if sel.get("auto_replied"):
                status = sel.get("auto_reply_status","Sent ✓")
                st.markdown(f"""
<div style="background:rgba(20,184,166,.1);border:1px solid rgba(20,184,166,.5);
  border-left:3px solid #2dd4bf;border-radius:10px;padding:14px 18px;margin:12px 0;
  display:flex;align-items:center;gap:12px;animation:fadeUp .4s ease;box-shadow:0 0 20px rgba(20,184,166,.15);">
  <span style="font-size:18px;">↩</span>
  <div>
    <div style="font-size:14px;font-weight:700;color:#2dd4bf;">✓ Auto-reply sent successfully</div>
    <div style="font-size:12px;color:#64748b;margin-top:3px;">Status: {html.escape(str(status))}</div>
  </div>
</div>""", unsafe_allow_html=True)

            st.markdown('<div class="sec-label">AI Summary</div>', unsafe_allow_html=True)
            st.info(sel.get("summary") or "—")

            st.markdown('<div class="sec-label">Suggested Action</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="action-card"><span>→</span>{esc(sel.get("action","—"))}</div>',
                        unsafe_allow_html=True)

            kws = sel.get("keywords",[])
            if kws:
                st.markdown('<div class="sec-label">Keywords</div>', unsafe_allow_html=True)
                st.markdown("".join(f'<span class="kchip">{html.escape(str(k))}</span>' for k in kws if k),
                            unsafe_allow_html=True)

            rd = sel.get("reply_draft","")
            if rd:
                st.markdown('<div class="sec-label">AI Reply Draft</div>', unsafe_allow_html=True)
                st.text_area("rd", value=rd, height=110, disabled=True,
                             label_visibility="collapsed", key=f"rd_{sel['id']}")
                st.download_button("⬇ Download reply", data=rd,
                                   file_name="reply.txt", mime="text/plain",
                                   key=f"dl_{sel['id']}")
        else:
            st.markdown("""
<div class="empty-state" style="padding:90px 20px;">
  <div class="empty-icon">📭</div>
  <div class="empty-text">Select an email or start monitoring</div>
</div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — MONITOR
# ══════════════════════════════════════════════════════════════════════════════
with t2:
    if st.session_state["monitoring"]:
        elapsed    = int(time.time() - st.session_state["_mon_start"])
        hrs,rem    = divmod(elapsed,3600); mins,sec = divmod(rem,60)
        uptime     = f"{hrs:02d}:{mins:02d}:{sec:02d}"
        next_in    = max(0, int(st.session_state["cfg_interval"] - (time.time()-st.session_state["_last_poll"])))
        last_chk   = st.session_state["last_check"] or "pending..."

        st.markdown(f"""
<div class="mon-live">
  <div class="mon-live-header">
    <div class="sdot on"></div>
    <div class="mon-live-title" style="font-size:16px;font-weight:700;color:#4ade80;text-shadow:0 0 20px rgba(74,222,128,.3);">● Monitoring Active — Running 24/7 until you click Stop</div>
  </div>
  <div class="mon-metrics">
    <div class="mon-metric">
      <div class="mon-metric-lbl">Uptime</div>
      <div class="mon-metric-val green" style="color:#4ade80;text-shadow:0 0 20px rgba(74,222,128,.4)">{uptime}</div>
    </div>
    <div class="mon-metric">
      <div class="mon-metric-lbl">Next check in</div>
      <div class="mon-metric-val blue" style="color:#60a5fa;text-shadow:0 0 20px rgba(96,165,250,.4)">{next_in}s</div>
    </div>
    <div class="mon-metric">
      <div class="mon-metric-lbl">Last checked</div>
      <div class="mon-metric-val white" style="color:#e2e8f0">{last_chk}</div>
    </div>
  </div>
  <div class="mon-footer">
    📧 <strong style="color:#94a3b8;">{st.session_state['cfg_email']}</strong>
    &nbsp;·&nbsp; Interval: <strong>{st.session_state['cfg_interval']}s</strong>
    &nbsp;·&nbsp; Emails: <strong>{len(emails)}</strong>
    &nbsp;·&nbsp; Auto-replied: <strong>{sum(1 for x in emails if x.get('auto_replied'))}</strong>
  </div>
</div>
""", unsafe_allow_html=True)

        if st.button("⏹  Stop monitoring", use_container_width=True):
            st.session_state["monitoring"] = False; st.rerun()

        # 24/7 poll loop
        now = time.time()
        if now - st.session_state["_last_poll"] >= st.session_state["cfg_interval"]:
            st.session_state["_last_poll"] = now
            first = not st.session_state["_first_done"]
            with st.spinner("Checking inbox..."):
                new_emails = fetch_emails(
                    st.session_state["cfg_email"], st.session_state["cfg_password"],
                    st.session_state["cfg_imap"], st.session_state["seen_uids"], first_run=first,
                )
            st.session_state["_first_done"] = True
            for em in new_emails:
                entry = process(em)
                st.session_state.emails.insert(0, entry)
                st.session_state.seen_uids.add(em["uid"])
                st.session_state["new_flag"] = entry
            if new_emails:
                st.session_state["last_check"] = datetime.now().strftime("%H:%M:%S"); st.rerun()

        time.sleep(1); st.rerun()

    else:
        st.markdown('<div class="mon-off" style="display:flex;align-items:center;gap:10px;background:rgba(239,68,68,.06);border:1px solid rgba(239,68,68,.2);border-radius:12px;padding:14px 18px;margin-bottom:20px;font-size:13px;color:#f87171;"><div class="sdot off"></div>Monitoring is off — configure below and click Start</div>',
                    unsafe_allow_html=True)

        st.markdown('<div class="settings-card">', unsafe_allow_html=True)
        st.markdown("#### ⚙️ Connection settings")
        st.caption("Gmail: Google Account → Security → 2-Step Verification → App Passwords")

        c1,c2 = st.columns(2)
        with c1:
            cfg_email    = st.text_input("Email address", value=st.session_state["cfg_email"], placeholder="you@gmail.com")
            cfg_password = st.text_input("App password",  value=st.session_state["cfg_password"], type="password")
            imap   = {"30 seconds":30,"1 minute":60,"2 minutes":120,"5 minutes":300}
            cur_lbl = min(imap, key=lambda k: abs(imap[k]-st.session_state["cfg_interval"]))
            chosen  = st.selectbox("Check inbox every", list(imap.keys()),
                                   index=list(imap.keys()).index(cur_lbl),
                                   help="Monitoring runs 24/7 until you click Stop")
            cfg_interval = imap[chosen]
        with c2:
            cfg_imap = st.text_input("IMAP server", value=st.session_state["cfg_imap"])
            cfg_smtp = st.text_input("SMTP server", value=st.session_state["cfg_smtp"])
            cfg_port = st.number_input("SMTP port",  value=st.session_state["cfg_port"], step=1)
        
        if st.button("▶  Start 24/7 Monitoring", type="primary", use_container_width=True):
            if not cfg_email or not cfg_password:
                st.error("Enter your email address and app password first.")
            else:
                st.session_state.update({
                    "monitoring":True, "cfg_email":cfg_email, "cfg_password":cfg_password,
                    "cfg_imap":cfg_imap, "cfg_smtp":cfg_smtp, "cfg_port":int(cfg_port),
                    "cfg_interval":cfg_interval, "_first_done":False,
                    "_last_poll":0, "_mon_start":time.time(),
                })
                st.rerun()

    if st.session_state["monitor_error"]:
        st.error(f"Connection error: {st.session_state['monitor_error']}")
        st.session_state["monitor_error"] = ""


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — AUTO-REPLY RULES
# ══════════════════════════════════════════════════════════════════════════════
with t3:
    # Header
    st.markdown("""
<div style="background:rgba(59,130,246,.1);border:1px solid rgba(59,130,246,.3);border-radius:12px;
  padding:14px 18px;margin-bottom:20px;font-size:13px;color:#93c5fd;line-height:1.6;">
  <strong style="color:#60a5fa;">How it works:</strong> Add sender email + reply subject + reply body.
  When a new email arrives from a matching sender, the reply is sent <strong>automatically</strong> via SMTP.
  The match is partial — <code style="background:rgba(255,255,255,.1);padding:1px 6px;border-radius:4px;">gmail.com</code>
  matches all Gmail senders.
</div>
""", unsafe_allow_html=True)

    # Add Rule Form
    st.markdown('<div class="settings-card">', unsafe_allow_html=True)
    st.markdown("**➕ Add new rule**")

    r_sender  = st.text_input("Sender email (full or partial match)",
                               placeholder="boss@company.com  or  gmail.com  or  john",
                               key="r_sender_input")
    r_subject = st.text_input("Reply subject",
                               placeholder="Re: Got your email",
                               key="r_subject_input")
    r_body    = st.text_area("Reply body", height=120,
                              placeholder="Hi,\n\nThank you for your email. I will get back to you shortly.\n\nBest regards",
                              key="r_body_input")

    col_add, col_test = st.columns(2)
    with col_add:
        if st.button("➕ Add rule", type="primary", use_container_width=True):
            if r_sender.strip() and r_subject.strip() and r_body.strip():
                st.session_state["rules"].append({
                    "sender":  r_sender.strip(),
                    "subject": r_subject.strip(),
                    "body":    r_body.strip(),
                    "sent_count": 0,
                })
                st.success(f"✓ Rule added — will auto-reply to emails from: {r_sender.strip()}")
                st.rerun()
            else:
                st.error("Fill in all three fields: sender, subject, and body.")

    with col_test:
        if st.button("🧪 Test SMTP connection", use_container_width=True,
                     help="Verify your SMTP credentials work before relying on auto-reply"):
            cfg = st.session_state
            email_val    = cfg.get("cfg_email","").strip()
            password_val = cfg.get("cfg_password","").strip()
            smtp_val     = cfg.get("cfg_smtp","smtp.gmail.com")
            port_val     = cfg.get("cfg_port", 587)

            if not email_val:
                st.error("❌ Email address not set — go to Monitor tab and enter your email.")
            elif not password_val:
                st.error("❌ App password not set — go to Monitor tab and enter your Gmail App Password.")
            else:
                with st.spinner(f"Connecting to {smtp_val}:{port_val}..."):
                    res = send_reply(
                        email_val, password_val, smtp_val, port_val,
                        email_val,  # send test to yourself
                        "✅ Email Watcher AI — SMTP Test",
                        f"This is an automated SMTP test from Email Watcher AI.\n\nSent from: {email_val}\nSMTP: {smtp_val}:{port_val}\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nYour auto-reply is working correctly!",
                    )
                if res is True:
                    st.success(f"✅ SMTP works! Test email sent to {email_val}. Check your inbox.")
                else:
                    st.error(f"❌ {res}")

    st.markdown("</div>", unsafe_allow_html=True)

    # Rules list
    rules = st.session_state["rules"]
    if not rules:
        st.markdown("""
<div class="empty-state" style="padding:40px;">
  <div class="empty-icon">📋</div>
  <div class="empty-text">No rules yet. Add one above.<br>
  <span style="font-size:12px;color:#334155;">Rules trigger automatically when monitoring is active.</span></div>
</div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"**{len(rules)} active rule{'s' if len(rules)!=1 else ''}**")
        st.markdown("")
        for i, rule in enumerate(rules):
            rc1, rc2, rc3 = st.columns([6, 2, 1])
            with rc1:
                sent = rule.get("sent_count", 0)
                st.markdown(f"""
<div class="rule-card" style="border-color:rgba(59,130,246,.25);">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
    <div class="rlabel" style="margin:0;">Rule #{i+1}</div>
    <span style="font-size:10px;color:#4ade80;background:rgba(34,197,94,.1);
      border:1px solid rgba(34,197,94,.2);border-radius:10px;padding:2px 8px;">
      {sent} sent
    </span>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
    <div>
      <div class="rlabel">Match sender</div>
      <div class="rvalue" style="color:#60a5fa;font-family:'JetBrains Mono',monospace;font-size:12px;">
        {html.escape(rule["sender"])}
      </div>
    </div>
    <div>
      <div class="rlabel">Reply subject</div>
      <div class="rvalue" style="color:#e2e8f0;">{html.escape(rule["subject"])}</div>
    </div>
  </div>
  <div style="margin-top:8px;">
    <div class="rlabel">Reply body</div>
    <div class="rvalue" style="font-size:12px;color:#94a3b8;white-space:pre-line;">{html.escape(rule["body"][:150])}{"..." if len(rule["body"])>150 else ""}</div>
  </div>
</div>""", unsafe_allow_html=True)
            with rc2:
                # Default test address to the rule's sender
                default_test = rule["sender"] if "@" in rule["sender"] else ""
                test_to = st.text_input("Send test to:",
                                         value=default_test,
                                         key=f"test_to_{i}",
                                         help="Send a test reply to this address")
                if st.button("📨 Send test reply", key=f"send_test_{i}", use_container_width=True):
                    cfg = st.session_state
                    to_addr = test_to.strip() or cfg.get("cfg_email","")
                    if not cfg.get("cfg_email") or not cfg.get("cfg_password"):
                        st.error("Set credentials in Monitor tab first.")
                    elif not to_addr:
                        st.warning("Enter a recipient email address.")
                    else:
                        with st.spinner(f"Sending to {to_addr}..."):
                            res = send_reply(
                                cfg["cfg_email"], cfg["cfg_password"],
                                cfg.get("cfg_smtp","smtp.gmail.com"),
                                cfg.get("cfg_port", 587),
                                to_addr, rule["subject"], rule["body"]
                            )
                        if res is True:
                            st.success(f"✅ Reply sent to {to_addr}!")
                            rule["sent_count"] = rule.get("sent_count",0) + 1
                            st.rerun()
                        else:
                            st.error(f"❌ {res}")
            with rc3:
                st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                if st.button("🗑", key=f"dr_{i}", help="Delete rule"):
                    st.session_state["rules"].pop(i)
                    st.rerun()

    # ── Auto-reply activity log ──
    log = st.session_state.get("auto_reply_log", [])
    if log:
        st.markdown("")
        st.markdown("**📨 Auto-reply activity log**")
        for entry in log[:10]:
            color = "#4ade80" if "Sent" in entry["status"] else "#f87171"
            st.markdown(f"""
<div style="background:rgba(15,22,40,.9);border:1px solid rgba(255,255,255,.08);
  border-left:3px solid {color};border-radius:8px;padding:10px 14px;margin-bottom:6px;
  display:flex;justify-content:space-between;align-items:center;">
  <div>
    <span style="font-size:12px;color:#94a3b8;font-family:monospace;">{html.escape(entry['time'])}</span>
    &nbsp;→&nbsp;
    <span style="font-size:13px;color:#e2e8f0;font-weight:600;">{html.escape(entry['to'])}</span>
    &nbsp;·&nbsp;
    <span style="font-size:12px;color:#64748b;">{html.escape(entry['subject'])}</span>
  </div>
  <span style="font-size:12px;color:{color};font-weight:600;">{html.escape(entry['status'])}</span>
</div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — PASTE & ANALYZE
# ══════════════════════════════════════════════════════════════════════════════
with t4:
    st.markdown("#### 📝 Paste & analyze manually")
    st.caption("Analyze any email without connecting your inbox.")

    email_input = st.text_area("", height=200, label_visibility="collapsed",
        placeholder="From: sender@example.com\nSubject: Q2 Review\n\nHi, can we meet Thursday at 3pm?")

    if st.button("✨  Analyze with GPT-4o", type="primary", use_container_width=True):
        if email_input.strip():
            with st.spinner("Analyzing with GPT-4o..."):
                result = analyze(email_input)
            if result:
                entry = {
                    "id":int(datetime.now().timestamp()*1000),
                    "uid":f"manual_{int(time.time())}",
                    "from":  clean(extract_header(email_input,"from") or "Unknown"),
                    "subject":clean(extract_header(email_input,"subject") or "(no subject)"),
                    "time":  datetime.now().strftime("%H:%M"),
                    "body":  clean(email_input)[:400],
                    "summary":   clean(result.get("summary","")),
                    "category":  result.get("category","Other"),
                    "priority":  result.get("priority","Low"),
                    "sentiment": result.get("sentiment","Neutral"),
                    "action":    clean(result.get("action","")),
                    "keywords":  [clean(k) for k in result.get("keywords",[]) if k],
                    "reply_draft":clean(result.get("reply_draft","")),
                    "auto_replied":False, "is_new":True,
                }
                st.session_state.emails.insert(0, entry)
                st.session_state.selected = entry["id"]
                st.rerun()
            else:
                st.error("Analysis failed. Check your OPENAI_API_KEY in .env")
        else:
            st.warning("Paste some email content first.")

st.markdown('</div>', unsafe_allow_html=True)