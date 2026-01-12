# Flask Sample App

A simple Flask application with a single API endpoint.

## Setup

1. Create a virtual environment with uv (optional - specify Python version):
```bash
# Create venv with default Python version
uv venv

# Or create venv with a specific Python version
uv venv --python 3.11
# or shorthand:
uv venv -p 3.12

# You can also specify the full path or use python3.x
uv venv --python python3.11
```

2. Activate the virtual environment:
```bash
source .venv/bin/activate  # On macOS/Linux
# On Windows: .venv\Scripts\activate
```

3. Install dependencies using pyproject.toml:
```bash
uv pip install -e .
```

Or simply sync all dependencies:
```bash
uv sync
```

## Running the App

### Normal Mode
```bash
python app.py
```

The app will run on `http://localhost:5000` with debug mode enabled (hot reload on code changes).

### Running with Flask CLI (alternative)
```bash
# Set environment variables
export FLASK_APP=app.py
export FLASK_ENV=development  # Enables debug mode
flask run

# Or in one line
FLASK_APP=app.py FLASK_ENV=development flask run
```

### Running with Python Debugger
If you want to use a debugger (like pdb) to step through your code:

```bash
python -m pdb app.py
```

Or add breakpoints in your code:
```python
import pdb; pdb.set_trace()  # Add this line where you want to break
```

### Running in VS Code/Cursor Debugger
Create a `.vscode/launch.json` file with:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Flask",
            "type": "debugpy",
            "request": "launch",
            "module": "flask",
            "env": {
                "FLASK_APP": "app.py",
                "FLASK_ENV": "development"
            },
            "args": ["run", "--no-debugger", "--no-reload"],
            "jinja": true
        }
    ]
}
```

## Features

- 🔐 **Google OAuth 2.0 Authentication** - Secure login with your Google account
- 🌤️ **Weather Display** - Beautiful weather page with real-time data
- 📅 **Calendar Integration** - View today's meetings from Google Calendar
- 🔄 **Session Management** - Maintains login state across pages
- 👤 **User Profile** - Shows your Google profile picture and name

## Prerequisites

Before running the app, you need to:
1. Set up Google OAuth 2.0 credentials
2. Configure environment variables

**See [SETUP_GOOGLE_OAUTH.md](SETUP_GOOGLE_OAUTH.md) for detailed setup instructions.**

### Quick Setup

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Get your Google OAuth credentials from [Google Cloud Console](https://console.cloud.google.com/)

3. Update `.env` with your credentials:
```
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
SECRET_KEY=your-secret-key
```

## API Endpoints

### GET /

Root endpoint that redirects to:
- `/home` if user is logged in
- `/login-page` if user is not logged in

### GET /home

Dashboard/home page (requires login) with links to:
- Weather page
- Calendar page
- Shows user profile information

### GET /weather

Shows the weather page (requires login).

### GET /login

Displays the login page.

### POST /login

Authenticates user with username and password.

### GET /logout

Logs out the current user and redirects to login page.

### GET /mycalendar

Displays meetings from Google Calendar (requires login).

Query Parameters:
- `date` (optional): Date in YYYY-MM-DD format (defaults to today)

Examples:
- `http://localhost:5000/mycalendar` - Today's meetings
- `http://localhost:5000/mycalendar?date=2026-01-15` - Meetings for Jan 15, 2026

Features:
- Date picker to select any date
- Previous/Next day navigation buttons
- "Today" button to quickly return to current day
- Shows all meetings scheduled for the selected day
- Displays meeting time, title, description, location
- Shows number of attendees
- Links to open meetings in Google Calendar
- Distinguishes between all-day and timed events
- "TODAY" badge when viewing current day

### GET /hello

Returns your name as JSON.

Response:
```json
{
  "name": "Ashish"
}
```

Query Parameters:
- `city` (optional): City name (defaults to London)

Examples:
- Visit `http://localhost:5000/weather` - Shows weather for London
- Visit `http://localhost:5000/weather?city=Tokyo` - Shows weather for Tokyo
- Visit `http://localhost:5000/weather?city=New York` - Shows weather for New York

Features:
- Beautiful gradient UI with weather icons
- Real-time weather data (no API key needed!)
- Search for any city worldwide
- Shows temperature, feels like, humidity, and wind speed
- Weather emojis based on conditions

## Testing

### Test the JSON API:
```bash
curl http://localhost:5000/hello
```

### Test the Weather Page:
Open your browser and visit:
- `http://localhost:5000/weather`

Or test with curl:
```bash
curl "http://localhost:5000/weather?city=London"
```
