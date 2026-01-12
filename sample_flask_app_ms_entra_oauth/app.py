import os
import json
from flask import Flask, redirect, url_for, session, request
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

oauth = OAuth(app)

microsoft = oauth.register(
    name="microsoft",
    client_id=os.getenv("CLIENT_ID"),
    client_secret=os.getenv("CLIENT_SECRET"),
    server_metadata_url=f"https://login.microsoftonline.com/{os.getenv('TENANT_ID')}/v2.0/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid profile email User.Read"
    }
)

@app.route("/")
def home():
    if "user" in session:
        return f"""
        <h2>Welcome {session['user']['name']}</h2>
        <p>Email: {session['user'].get('email')}</p>
        <a href="/logout">Logout</a>
        """
    return '<a href="/login">Login with Microsoft</a>'

@app.route("/login")
def login():
    redirect_uri = url_for("auth_callback", _external=True)
    return microsoft.authorize_redirect(redirect_uri)

@app.route("/auth/callback")
def auth_callback():
    print("auth_callback")
    print("Authorization code:", request.args.get("code"))
    
    token = microsoft.authorize_access_token()
    
    print("Token:", json.dumps(token, indent=4))
    user = token.get("userinfo")
    session["user"] = user
    return redirect(url_for("home"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(
        "https://login.microsoftonline.com/common/oauth2/v2.0/logout"
        "?post_logout_redirect_uri=http://localhost:5000/"
    )

if __name__ == "__main__":
    app.run(debug=True)
