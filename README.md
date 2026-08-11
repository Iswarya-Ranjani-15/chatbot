# Universal AI Chatbot

A reusable Flask + Gemini + Firebase chatbot framework designed so the interface, authentication, chat history, profile settings, theme system, and deployment structure stay the same while the bot's domain and purpose are changed from one file:

`config/universal_config.json`

## Features

- Firebase Google sign-in
- Firebase email/password registration and login
- Password reset
- Persistent user profile
- Firestore conversation history
- New chat
- Chat search
- Light / dark / system theme
- User-selectable accent colors
- Responsive desktop/mobile UI
- Gemini-powered chat
- Render deployment
- Universal domain/persona configuration

## 1. Create the project

Open this folder in VS Code.

Create a virtual environment:

### Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Firebase

Create a Firebase project.

Enable:

- Authentication -> Sign-in method -> Google
- Authentication -> Sign-in method -> Email/Password
- Firestore Database

For local server credentials:

1. Firebase Console -> Project settings -> Service accounts
2. Generate a new private key
3. Save it as `firebase-service-account.json` in this folder
4. Never commit it

For the browser Firebase configuration:

1. Firebase Console -> Project settings
2. Add/register a Web app
3. Copy the Web SDK configuration
4. Put its values into `config/universal_config.json` under `firebase.web_config`

In Firebase Authentication -> Settings -> Authorized domains, add your local and Render domains.

## 3. Gemini

Get a Gemini API key and set it in `.env`.

Copy:

```bash
copy .env.example .env
```

Then edit `.env`.

## 4. Run locally

```bash
python app.py
```

Open:

`http://localhost:5000`

## 5. Change the chatbot domain

Do NOT rewrite the HTML, CSS, JavaScript, Firebase code, or Flask routes.

Edit only:

`config/universal_config.json`

Change:

- `bot.name`
- `bot.domain`
- `branding`
- `ai.system_prompt`
- `behavior.allowed_topics`
- `behavior.restricted_topics`
- `behavior.rules`
- `behavior.limitations`
- `behavior.fallback_message`
- `interface.suggestions`
- `interface.default_accent`

Example:

```json
"bot": {
  "name": "GovAssist",
  "short_name": "G",
  "domain": "Government Services",
  "version": "1.0.0"
}
```

Then update the AI instructions and behavior fields for that domain.

The application architecture remains unchanged.

## 6. Render

Push this folder to GitHub.

In Render:

1. New -> Web Service
2. Connect the GitHub repository
3. Build command:

```bash
pip install -r requirements.txt
```

4. Start command:

```bash
gunicorn app:app
```

5. Add environment variables:

- `FLASK_SECRET_KEY`
- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `ACTIVE_CONFIG=universal_config.json`
- `FIREBASE_SERVICE_ACCOUNT_JSON`

For `FIREBASE_SERVICE_ACCOUNT_JSON`, paste the complete Firebase service-account JSON.

Do not upload the service-account JSON to GitHub.

## 7. Firestore structure

The backend uses:

```text
users/{uid}
users/{uid}/conversations/{conversationId}
```

A user profile stores preferences such as:

- display name
- theme
- accent color
- enter-to-send
- timestamp preference

Each conversation stores its title and messages.

## Important security note

The browser Firebase config is not the same thing as the Firebase Admin service-account secret. The service-account JSON must remain private.

Before production use, create restrictive Firestore rules and review authentication/security settings.
