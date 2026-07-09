Part 1: The Project Structure (How files talk to each other)
Your files are organized using the Application Factory Pattern. This keeps your code clean and prevents it from getting tangled up as it grows.

Plaintext
FLASK_APP/
│
├── app/                  └── This folder holds your core application logic
│   ├── templates/        └── Holds your HTML pages (what the user sees)
│   │   ├── dashboard.html
│   │   └── index.html
│   ├── __init__.py       └── Creates your app, setups Google login, and handles URLs
│   └── models.py         └── Defines what a "User" looks like in the database
│
└── run.py                └── The ignition switch. Run this file to start the server
FLASK_APP/
│
├── app/                  └── This folder holds your core application logic
│   ├── templates/        └── Holds your HTML pages (what the user sees)
│   │   ├── dashboard.html
│   │   └── index.html
│   ├── __init__.py       └── Creates your app, setups Google login, and handles URLs
│   └── models.py         └── Defines what a "User" looks like in the database
│
└── run.py                └── The ignition switch. Run this file to start the server


Part 2: Line-by-Line Code Explanation

1. The Entry Point (run.py)
Python
from app import create_app
app = create_app()
What it means: "Go into the app folder, find the create_app instructions, and build my website application."

Python
if __name__ == '__main__':
    app.run(debug=True)
What it means: "If I launch this file directly, start the local webserver. Turn on debug mode so if I make a mistake, show me the error details immediately."

2. The Blueprint (app/models.py)
This file tells your database (SQLite) exactly what information to save about a user.

Python
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
What it means: Every user gets a unique, automatic ID number (1, 2, 3...) so the database can find them quickly.

Python
    google_id = db.Column(db.String(200), unique=True, nullable=True)
What it means: Saves the long identification number that Google assigns to that person. No two users can have the same Google ID (unique=True).

Python
    name = db.Column(db.String(200))
    email = db.Column(db.String(200), unique=True)
    picture = db.Column(db.String(300))
What it means: Saves their display name, their unique email address, and a web link to their Google profile picture.

3. The Core Engine (app/__init__.py)
This is the heart of your application. It handles setting up Google OAuth and routing pages.

App Setup:
Python
db = SQLAlchemy()
oauth = OAuth()
What it means: Create empty slots for our Database manager and our OAuth (Google Login) manager.

Python
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///project.db'
What it means: Set a secret key to keep user sessions secure, and create a local database file named project.db.

The Google Handshake Setup:
Python
google = oauth.register(
    name="google",
    client_id="...",
    client_secret="..."
    ...
)
What it means: This registers your application with Google using your special credentials (client_id and secret). It establishes the exact web addresses (URLs) your app needs to talk to Google safely.

The Web Routes (URLs):
A. The Landing Page (/)
Python
@app.route('/')
def index():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
What it means: When someone visits your homepage, look at their browser "cookies" (session). If a user_id is saved there, look up that user in our database and show them the logged-in home page. Otherwise, show them the "Login with Google" button.

B. The Login Trigger (/login)
Python
@app.route('/login')
def login():
    redirect_uri = url_for('auth_callback', _external=True)
    return google.authorize_redirect(redirect_uri)
What it means: When a user clicks "Login", pack up a return address (auth_callback) and send the user away to Google's official login screen.

C. The Catch Basin (/auth/callback)
Python
@app.route("/auth/callback")
def auth_callback():
    token = google.authorize_access_token()
    resp = google.get('userinfo')
    user_info = resp.json()
What it means: After the user types their password on Google's website, Google sends them back here with a digital "token" (a key). We use this token to ask Google, "Hey, what is this user's name, email, and picture?"

Python
    user = User.query.filter_by(google_id=google_id).first()
    if not user:
        user = User(google_id=google_id, name=name, email=email, picture=picture)
        db.session.add(user)
        db.session.commit()
What it means: Check our local database. Have we seen this Google ID before? If no, create a brand new account for them using their Google details and save it.

Python
    session['user_id'] = user.id
    return redirect(url_for('dashboard'))
What it means: Save their account ID inside their browser cookie storage (session) so the website remembers them, then automatically forward them to the dashboard.

4. The HTML Templates (index.html & dashboard.html)
These files use Jinja syntax ({% if %} and {{ }}) to toggle what things are displayed dynamically.

HTML
{% if user %}
  <h2> Welcome , {{ user.name }}</h2>
  <img src="{{ user.picture }}">
{% else %}
  <h2>Login with google</h2>
  <a href="/login" class="btn btn-danger">Login</a>
{% endif %}
What it means:

If the backend confirms a user is logged in (if user), read their data out of the database and show their real name and image on screen using {{ }} brackets.

If the user is a stranger (else), hide the personal profile info entirely and show a red Bootstrap login button pointing to /login.