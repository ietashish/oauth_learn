# Setting Up Google OAuth 2.0

Follow these steps to configure Google OAuth for your Flask app:

## Step 1: Create a Google Cloud Project

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Click on "Select a project" at the top
3. Click "New Project"
4. Enter a project name (e.g., "Flask Weather App")
5. Click "Create"

## Step 2: Configure OAuth Consent Screen

1. Go to "APIs & Services" → "OAuth consent screen"
2. Select "External" user type (unless you have a Google Workspace)
3. Click "Create"
4. Fill in the required fields:
   - **App name**: Flask Weather App
   - **User support email**: Your email
   - **Developer contact information**: Your email
5. Click "Save and Continue"
6. On the "Scopes" page, click "Add or Remove Scopes"
7. Search for and select these scopes:
   - `openid` (Basic user info)
   - `email` (User's email address)
   - `profile` (User's profile info)
   - Search for "calendar" and select: `https://www.googleapis.com/auth/calendar.readonly` (Read-only access to Google Calendar)
8. Click "Update" then "Save and Continue"
9. Add test users (your email) if in testing mode
10. Click "Save and Continue"

## Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Select "Web application"
4. Name it (e.g., "Flask Weather App Client")
5. Under "Authorized JavaScript origins", add:
   ```
   http://localhost:5000
   ```
6. Under "Authorized redirect URIs", add:
   ```
   http://localhost:5000/auth/callback
   ```
7. Click "Create"
8. A dialog will show your **Client ID** and **Client Secret**
9. **Copy these values** - you'll need them next!

## Step 4: Configure Your Application

1. Create a `.env` file in your project root:
   ```bash
   cp .env.example .env
   ```

2. Edit the `.env` file and add your credentials:
   ```
   GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-client-secret-here
   SECRET_KEY=your-random-secret-key-here
   FLASK_ENV=development
   ```

3. Generate a secure secret key (run in terminal):
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
   Copy the output and use it as your `SECRET_KEY`

## Step 5: Install Dependencies

```bash
uv sync
```

## Step 6: Run Your App

```bash
python app.py
```

Visit `http://localhost:5000` and you should see the Google Sign-In button!

## Troubleshooting

### "redirect_uri_mismatch" Error

Make sure the redirect URI in Google Cloud Console **exactly matches**:
```
http://localhost:5000/auth/callback
```

### "Access blocked: This app's request is invalid"

- Check that your OAuth consent screen is configured
- Verify your scopes include `openid`, `email`, and `profile`
- Make sure you've added your email as a test user (if in testing mode)

### "Invalid client" Error

- Double-check your `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in the `.env` file
- Make sure there are no extra spaces or quotes

## Production Deployment

When deploying to production:

1. Update authorized redirect URIs to include your production domain:
   ```
   https://yourdomain.com/auth/callback
   ```

2. Update authorized JavaScript origins:
   ```
   https://yourdomain.com
   ```

3. Change `FLASK_ENV` to `production` in `.env`

4. Use a strong, randomly generated `SECRET_KEY`

5. Consider publishing your OAuth consent screen (move from "Testing" to "Published")
