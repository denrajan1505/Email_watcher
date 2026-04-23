"""
smtp_test.py — Run this FIRST on your machine to verify SMTP works.
Usage: python smtp_test.py
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# ── Edit these ──────────────────────────────────────────────────────────────
EMAIL    = "dennraj1505@gmail.com"
PASSWORD = "twzrgdckgdzqwnyg"   # Gmail App Password (16 chars, no spaces)
SMTP     = "smtp.gmail.com"
PORT     = 587
# ────────────────────────────────────────────────────────────────────────────

def test_smtp():
    print("=" * 50)
    print("SMTP Connection Test")
    print(f"Server : {SMTP}:{PORT}")
    print(f"Account: {EMAIL}")
    print("=" * 50)

    try:
        msg = MIMEMultipart()
        msg["From"]    = EMAIL
        msg["To"]      = EMAIL
        msg["Subject"] = "✅ Email Watcher AI — SMTP Test"
        msg.attach(MIMEText(
            "SMTP is working!\n\nYour auto-reply is configured correctly.\n\n"
            "— Email Watcher AI", "plain"
        ))

        print("\nConnecting...")
        with smtplib.SMTP(SMTP, PORT, timeout=15) as s:
            s.ehlo()
            print("✓ Connected")
            s.starttls()
            s.ehlo()
            print("✓ TLS established")
            s.login(EMAIL, PASSWORD)
            print("✓ Authenticated")
            s.sendmail(EMAIL, [EMAIL], msg.as_string())
            print("✓ Email sent!")
            print(f"\n✅ SUCCESS — Check {EMAIL} inbox for test email")

    except smtplib.SMTPAuthenticationError:
        print("\n❌ AUTH FAILED")
        print("Your App Password is wrong or expired.")
        print("Fix: Go to myaccount.google.com → Security → App Passwords")
        print("     Delete old one, generate a new 16-char App Password")
        print("     Make sure 2-Step Verification is ON")

    except smtplib.SMTPConnectError as e:
        print(f"\n❌ CANNOT CONNECT: {e}")
        print("Check your internet connection and firewall settings")

    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {e}")

if __name__ == "__main__":
    test_smtp()
