from flask import Flask, jsonify, render_template, request, redirect, url_for, session
from functools import wraps
import requests
import os
from dotenv import load_dotenv
from authlib.integrations.flask_client import OAuth

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# OAuth Configuration
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=os.getenv('GOOGLE_CLIENT_ID'),
    client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile https://www.googleapis.com/auth/calendar.readonly'
    }
)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            # Store the page user was trying to access
            session['next_url'] = request.url
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    # Redirect to home if logged in, otherwise to login page
    if 'user' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login_page'))

@app.route('/home')
@login_required
def home():
    return render_template('home.html')

@app.route('/login')
def login():
    # If already logged in, redirect to weather
    if 'user' in session:
        return redirect(url_for('weather'))
    
    # Generate the redirect URI for the callback
    redirect_uri = url_for('auth_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/auth/callback')
def auth_callback():
    try:
        # Get the access token
        token = google.authorize_access_token()
        print(token)
        
        # Get user info from Google
        user_info = token.get('userinfo')
        
        if user_info:
            session['user'] = {
                'email': user_info.get('email'),
                'name': user_info.get('name'),
                'picture': user_info.get('picture'),
                'sub': user_info.get('sub')  # Google user ID
            }
            
            # Store the OAuth token for API calls (Calendar, etc.)
            session['oauth_token'] = {
                'access_token': token.get('access_token'),
                'token_type': token.get('token_type'),
                'expires_at': token.get('expires_at')
            }
            
            # Redirect to the page user was trying to access, or default to home
            next_url = session.pop('next_url', None)
            if next_url:
                return redirect(next_url)
            return redirect(url_for('home'))
        else:
            return 'Failed to get user information', 400
            
    except Exception as e:
        return f'Authentication failed: {str(e)}', 400

@app.route('/logout')
def logout():
    print(session)
    session.clear()
    return redirect(url_for('login_page'))

@app.route('/login-page')
def login_page():
    # If already logged in, redirect to weather
    if 'user' in session:
        return redirect(url_for('weather'))
    
    return render_template('login.html')

@app.route('/hello', methods=['GET'])
def hello():
    print("Hello, World!")
    return jsonify({"name": "Ashish Gupta"})

@app.route('/mycalendar')
@login_required
def my_calendar():
    from datetime import datetime, timezone, timedelta
    
    try:
        # Get the access token from session
        oauth_token = session.get('oauth_token')
        if not oauth_token:
            return 'No access token found. Please login again.', 401
        
        # Get the selected date from query params, default to today
        selected_date_str = request.args.get('date')
        
        if selected_date_str:
            try:
                # Parse the date from YYYY-MM-DD format
                selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').replace(tzinfo=timezone.utc)
            except ValueError:
                selected_date = datetime.now(timezone.utc)
        else:
            selected_date = datetime.now(timezone.utc)
        
        # Get date range (start and end of selected day in UTC)
        day_start = selected_date.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = selected_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Calculate yesterday and tomorrow for navigation
        yesterday = (selected_date - timedelta(days=1)).strftime('%Y-%m-%d')
        tomorrow = (selected_date + timedelta(days=1)).strftime('%Y-%m-%d')
        today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        selected_date_formatted = selected_date.strftime('%Y-%m-%d')
        is_today = selected_date_formatted == today
        
        # Prepare API request to Google Calendar
        headers = {
            'Authorization': f"Bearer {oauth_token['access_token']}",
            'Accept': 'application/json'
        }
        
        params = {
            'timeMin': day_start.isoformat(),
            'timeMax': day_end.isoformat(),
            'singleEvents': True,
            'orderBy': 'startTime',
            'maxResults': 50
        }
        
        # Call Google Calendar API
        response = requests.get(
            'https://www.googleapis.com/calendar/v3/calendars/primary/events',
            headers=headers,
            params=params
        )
        
        if response.status_code == 200:
            calendar_data = response.json()
            events = calendar_data.get('items', [])
            
            # Parse events for display
            parsed_events = []
            for event in events:
                start = event.get('start', {})
                end = event.get('end', {})
                
                # Handle all-day events vs timed events
                if 'dateTime' in start:
                    start_time = datetime.fromisoformat(start['dateTime'].replace('Z', '+00:00'))
                    end_time = datetime.fromisoformat(end['dateTime'].replace('Z', '+00:00'))
                    time_str = f"{start_time.strftime('%I:%M %p')} - {end_time.strftime('%I:%M %p')}"
                    is_all_day = False
                else:
                    time_str = "All day"
                    is_all_day = True
                
                parsed_events.append({
                    'summary': event.get('summary', 'No title'),
                    'time': time_str,
                    'is_all_day': is_all_day,
                    'description': event.get('description', ''),
                    'location': event.get('location', ''),
                    'attendees': len(event.get('attendees', [])),
                    'link': event.get('htmlLink', '')
                })
            
            return render_template(
                'calendar.html', 
                events=parsed_events, 
                display_date=selected_date.strftime('%A, %B %d, %Y'),
                selected_date=selected_date_formatted,
                yesterday=yesterday,
                tomorrow=tomorrow,
                today=today,
                is_today=is_today
            )
        elif response.status_code == 401:
            # Token expired or invalid
            session.clear()
            return redirect(url_for('login'))
        else:
            return f'Failed to fetch calendar events: {response.status_code} - {response.text}', 400
            
    except Exception as e:
        return f'Error fetching calendar: {str(e)}', 500

@app.route('/weather', methods=['GET'])
@login_required
def weather():
    city = request.args.get('city', 'London')
    
    try:
        # Using wttr.in API - no API key required!
        response = requests.get(f'https://wttr.in/{city}?format=j1')
        
        if response.status_code == 200:
            data = response.json()
            current = data['current_condition'][0]
            
            # Map weather codes to emojis
            weather_icons = {
                '113': '☀️',  # Sunny
                '116': '⛅',  # Partly cloudy
                '119': '☁️',  # Cloudy
                '122': '☁️',  # Overcast
                '143': '🌫️',  # Mist
                '176': '🌦️',  # Patchy rain
                '179': '🌨️',  # Patchy snow
                '182': '🌧️',  # Patchy sleet
                '185': '🌧️',  # Patchy freezing drizzle
                '200': '⛈️',  # Thundery outbreaks
                '227': '🌨️',  # Blowing snow
                '230': '❄️',  # Blizzard
                '248': '🌫️',  # Fog
                '260': '🌫️',  # Freezing fog
                '263': '🌦️',  # Patchy light drizzle
                '266': '🌧️',  # Light drizzle
                '281': '🌧️',  # Freezing drizzle
                '284': '🌧️',  # Heavy freezing drizzle
                '293': '🌦️',  # Patchy light rain
                '296': '🌧️',  # Light rain
                '299': '🌧️',  # Moderate rain at times
                '302': '🌧️',  # Moderate rain
                '305': '🌧️',  # Heavy rain at times
                '308': '🌧️',  # Heavy rain
                '311': '🌧️',  # Light freezing rain
                '314': '🌧️',  # Moderate or heavy freezing rain
                '317': '🌨️',  # Light sleet
                '320': '🌨️',  # Moderate or heavy sleet
                '323': '🌨️',  # Patchy light snow
                '326': '🌨️',  # Light snow
                '329': '🌨️',  # Patchy moderate snow
                '332': '❄️',  # Moderate snow
                '335': '❄️',  # Patchy heavy snow
                '338': '❄️',  # Heavy snow
                '350': '🌧️',  # Ice pellets
                '353': '🌦️',  # Light rain shower
                '356': '🌧️',  # Moderate or heavy rain shower
                '359': '🌧️',  # Torrential rain shower
                '362': '🌨️',  # Light sleet showers
                '365': '🌨️',  # Moderate or heavy sleet showers
                '368': '🌨️',  # Light snow showers
                '371': '❄️',  # Moderate or heavy snow showers
                '374': '🌧️',  # Light showers of ice pellets
                '377': '🌧️',  # Moderate or heavy showers of ice pellets
                '386': '⛈️',  # Patchy light rain with thunder
                '389': '⛈️',  # Moderate or heavy rain with thunder
                '392': '⛈️',  # Patchy light snow with thunder
                '395': '⛈️',  # Moderate or heavy snow with thunder
            }
            
            weather_code = current['weatherCode']
            icon = weather_icons.get(weather_code, '🌤️')
            
            weather_data = {
                'city': city.title(),
                'temperature': current['temp_C'],
                'feels_like': current['FeelsLikeC'],
                'description': current['weatherDesc'][0]['value'],
                'humidity': current['humidity'],
                'wind_speed': current['windspeedKmph'],
                'icon': icon
            }
            
            return render_template('weather.html', weather=weather_data, city=city)
        else:
            return render_template('weather.html', error='City not found. Please try again.', city=city)
            
    except Exception as e:
        return render_template('weather.html', error=f'Error fetching weather data: {str(e)}', city=city)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
