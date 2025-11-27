# Email Configuration Guide

Your portfolio website is now ready to receive contact messages! To enable email functionality, follow these steps:

## Setup Instructions

### 1. Background — App Passwords may be unavailable

Google started restricting "App Passwords" availability for many personal accounts in some regions (including parts of India). If your account falls into the restricted category you described, you will not see the "App passwords" option even with 2FA enabled. In that case, the SMTP-with-app-password approach will not work.

Two practical alternatives are provided below — choose one that fits you best:

Option A — Use a transactional email provider (recommended)
- Providers like SendGrid, Mailgun, or Amazon SES offer reliable API-based sending and a free tier for low volume. This approach is the simplest to configure and avoids Gmail restrictions.

How to use SendGrid (quick):
1. Create a free SendGrid account: https://signup.sendgrid.com/
2. Verify your sender identity (the "From" address) in SendGrid settings
3. Create an API key (Full Access or Mail Send)
4. Set the environment variable in PowerShell before running the app:

```powershell
$env:SENDGRID_API_KEY="your-sendgrid-api-key"
$env:SENDER_EMAIL="your-verified-sender@example.com"
python app.py
```

The app has built-in SendGrid support: when `SENDGRID_API_KEY` is present it will send via SendGrid.

Option B — Gmail using OAuth2 (advanced)
- If you prefer to continue with Gmail, you can send mail using Gmail's OAuth2 flow (no app password required). This requires creating a Google Cloud project, enabling the Gmail API, obtaining OAuth client credentials, and storing a refresh token for server-side use.

High-level steps for Gmail OAuth2:
1. Go to https://console.cloud.google.com/ and create a project
2. Enable the Gmail API for the project
3. Create OAuth 2.0 Client Credentials (type: "Desktop" or "Web application") and note the `client_id` and `client_secret`
4. Use a small script (or the Google OAuth playground) to obtain an access_token and refresh_token for your Gmail account
5. Store `client_id`, `client_secret`, and `refresh_token` as environment variables and update your backend to use the Gmail API or XOAUTH2 for SMTP

This method is more secure but also more involved. If you want, I can add an OAuth2 implementation to the project (it requires your consent to create credentials and copy the tokens).

### 2. Local env / `.env` (for SendGrid or SMTP fallback)

**On Windows (PowerShell) — SendGrid example:**
```powershell
$env:SENDGRID_API_KEY="your-sendgrid-api-key"
$env:SENDER_EMAIL="your-verified-sender@example.com"
python app.py
```

**Or create a `.env` file:**
```
SENDGRID_API_KEY=your-sendgrid-api-key
SENDER_EMAIL=your-verified-sender@example.com
```

If you still want to attempt SMTP via Gmail (not recommended when app passwords are disabled), set:
```
EMAIL_PASSWORD=your-app-password-if-you_have_one
SENDER_EMAIL=your@gmail.com
```

### 3. Install python dependencies (requests)

```powershell
pip install requests
```

### 4. Run Your Flask App

```powershell
python app.py
```

## How It Works

✅ When someone fills out the contact form on your website:
- They enter their name, email, subject, and message
- The form sends the data to your Flask backend
- Flask sends an email to `vvinaybadnoriya@gmail.com`
- The visitor gets a success confirmation message

## Troubleshooting

**Issue:** "Authentication failed"
- Solution: Double-check your app password is correct (16 characters)
- Make sure 2-Step Verification is enabled on your Google account

**Issue:** "Connection refused"
- Solution: Check internet connection and ensure port 465 is not blocked

**Issue:** Message sent but not received
- Solution: Check Gmail spam folder, add to contacts if needed

## Security Note

⚠️ Never hardcode passwords in your code! Always use environment variables.

---

Your portfolio is now complete with full email functionality! 🚀
