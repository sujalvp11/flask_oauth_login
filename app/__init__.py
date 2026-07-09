from flask import Flask, redirect, url_for, session, request, render_template
from flask_sqlalchemy import SQLAlchemy
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
import os

# 1. Load the keys from your local hidden .env file
load_dotenv()

# 1. Initialize extensions globally
db = SQLAlchemy()
oauth = OAuth()

def create_app():
    app = Flask(__name__)
    
    # 2. Use os.getenv to pull configurations safely
    app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'fallback-dev-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///project.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # 2. Bind extensions to the app instance
    db.init_app(app)
    oauth.init_app(app)

    # 3. Import models here to avoid circular dependency loops
    from app.models import User

    # Register Google OAuth client
    google = oauth.register(
        name="google",
        client_id=os.getenv("GOOGLE_CLIENT_ID"),
        client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
        access_token_url="https://oauth2.googleapis.com/token",
        authorize_url="https://accounts.google.com/o/oauth2/auth",
        api_base_url="https://www.googleapis.com/oauth2/v2/",
        client_kwargs={"scope": "email profile"}
    )

    with app.app_context():
        db.create_all()
    
    @app.route('/')
    def index():
        user = None
        if 'user_id' in session:
            user = User.query.get(session['user_id'])
        return render_template('index.html', user=user)
    
    @app.route("/auth/callback")
    def auth_callback():
        token = google.authorize_access_token()
        resp = google.get('userinfo')
        user_info = resp.json()

        google_id = user_info['id']
        name = user_info['name']
        email = user_info.get('email')
        picture = user_info.get('picture')

        user = User.query.filter_by(google_id=google_id).first()
        if not user:
            user = User(
                google_id=google_id,  
                name=name,
                email=email,
                picture=picture
            )
            db.session.add(user)
            db.session.commit()

        session['user_id'] = user.id  
        return redirect(url_for('dashboard'))
    
    @app.route('/login')
    def login():
        redirect_uri = url_for('auth_callback', _external=True)
        return google.authorize_redirect(redirect_uri)
    
    @app.route("/dashboard")
    def dashboard():
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        return render_template('dashboard.html', user=user)
    
    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for('index'))

    return app





