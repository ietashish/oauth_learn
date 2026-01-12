# Flask GitHub OAuth Demo

A simple Flask application that demonstrates GitHub OAuth authentication.

## Features

- 🔐 GitHub OAuth authentication
- 👤 User profile display
- 🎨 Modern, responsive UI
- 🛡️ Error handling and validation
- 🔄 Session management

## Prerequisites

- Python 3.7+
- A GitHub account
- GitHub OAuth App credentials

## Setup Instructions

### 1. Create a GitHub OAuth App

1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Click "New OAuth App"
3. Fill in the following details:
   - **Application name**: Flask OAuth Demo (or any name you prefer)
   - **Homepage URL**: `http://localhost:5000`
   - **Authorization callback URL**: `http://localhost:5000/callback`
4. Click "Register application"
5. Copy your **Client ID**
6. Generate a new **Client Secret** and copy it

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root (copy from `.env.example`):

```bash
cp .env.example .env
```

Edit the `.env` file and add your credentials:

```
SECRET_KEY=your-secret-key-here
GITHUB_CLIENT_ID=your_github_client_id_here
GITHUB_CLIENT_SECRET=your_github_client_secret_here
```

**Note**: Generate a secure random string for `SECRET_KEY`. You can use Python:

```python
python -c "import secrets; print(secrets.token_hex(32))"
```

### 4. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Usage

1. Open your browser and navigate to `http://localhost:5000`
2. Click "Sign in with GitHub"
3. Authorize the application on GitHub
4. You'll be redirected back to your profile page
5. Click "Logout" to sign out

## Project Structure

```
sample_flask_app_github_oauth/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── env_template.txt        # Environment variables template
├── .env                    # Environment variables (create this)
├── .gitignore              # Git ignore file
├── README.md               # This file
└── templates/              # HTML templates
    ├── home.html           # Login page template
    └── profile.html        # User profile template
```

## Security Notes

- Never commit your `.env` file to version control
- Always use HTTPS in production
- Keep your `CLIENT_SECRET` confidential
- Use a strong, random `SECRET_KEY`
- Consider implementing CSRF protection for production use

## OAuth Flow

1. User clicks "Login with GitHub"
2. App redirects to GitHub authorization page
3. User authorizes the app
4. GitHub redirects back to `/callback` with an authorization code
5. App exchanges the code for an access token
6. App uses the access token to fetch user information
7. User data is stored in the session
8. User is redirected to their profile page

## Troubleshooting

### "Missing required environment variables" error
- Make sure your `.env` file exists and contains all required variables
- Check that variable names match exactly (case-sensitive)

### "Error: No code provided" after GitHub login
- Verify your callback URL in GitHub OAuth App settings matches `http://localhost:5000/callback`
- Make sure you're using the correct Client ID

### "Failed to get access token"
- Check that your Client Secret is correct
- Ensure your GitHub OAuth App is not suspended

## Resources

- [GitHub OAuth Documentation](https://docs.github.com/en/developers/apps/building-oauth-apps/authorizing-oauth-apps)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Flask Sessions](https://flask.palletsprojects.com/en/2.3.x/quickstart/#sessions)

## License

MIT License - feel free to use this for learning and projects!
