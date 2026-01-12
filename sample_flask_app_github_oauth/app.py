import os
import requests
from flask import Flask, redirect, request, session, url_for, render_template
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")

# Validate required environment variables
if not CLIENT_ID or not CLIENT_SECRET:
    raise ValueError("Missing required environment variables: GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET")

GITHUB_AUTH_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_USER_API = "https://api.github.com/user"


@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("profile"))
    return render_template("home.html")


@app.route("/login")
def login():
    # Redirect to GitHub OAuth page with explicit callback URL
    callback_url = url_for("callback", _external=True)
    return redirect(
        f"{GITHUB_AUTH_URL}"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={callback_url}"
        f"&scope=read:user user:email"
    )


@app.route("/callback")
def callback():
    # Check for error from GitHub
    error = request.args.get("error")
    if error:
        return f"<h1>Error: {error}</h1><p>{request.args.get('error_description', 'Unknown error')}</p><a href='/'>Go Home</a>"
    
    code = request.args.get("code")
    if not code:
        return "<h1>Error: No code provided</h1><a href='/'>Go Home</a>"

    try:
        # Exchange code for access token
        token_response = requests.post(
            GITHUB_TOKEN_URL,
            headers={"Accept": "application/json"},
            data={
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "code": code,
            },
        )
        token_response.raise_for_status()
        token_data = token_response.json()
        print(token_data)
        # Check if we got an access token
        access_token = token_data.get("access_token")
        if not access_token:
            error_msg = token_data.get("error_description", "Failed to get access token")
            return f"<h1>Authentication Error</h1><p>{error_msg}</p><a href='/'>Go Home</a>"

        # Get user information
        user_response = requests.get(
            GITHUB_USER_API,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        user_response.raise_for_status()

        # Store user data in session
        session["user"] = user_response.json()
        return redirect(url_for("profile"))
    
    except requests.exceptions.RequestException as e:
        return f"<h1>Request Error</h1><p>Failed to communicate with GitHub: {str(e)}</p><a href='/'>Go Home</a>"
    except Exception as e:
        return f"<h1>Error</h1><p>An unexpected error occurred: {str(e)}</p><a href='/'>Go Home</a>"


@app.route("/profile")
def profile():
    user = session.get("user")
    if not user:
        return redirect(url_for("home"))

    return render_template(
        "profile.html",
        avatar_url=user.get('avatar_url', ''),
        login=user.get('login', 'Unknown'),
        id=user.get('id', 'N/A'),
        name=user.get('name', ''),
        email=user.get('email', ''),
        bio=user.get('bio', ''),
        public_repos=user.get('public_repos', 0),
        followers=user.get('followers', 0),
        html_url=user.get('html_url', '#')
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
