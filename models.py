from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Profile Information
    education_level = db.Column(db.String(50))
    field_of_study = db.Column(db.String(100))
    
    # Relationships
    profile = db.relationship('UserProfile', backref='user', uselist=False)
    assessments = db.relationship('Assessment', backref='user', lazy='dynamic')
    recommendations = db.relationship('Recommendation', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class UserProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Skills (stored as comma-separated or JSON)
    technical_skills = db.Column(db.Text)
    soft_skills = db.Column(db.Text)
    
    # Interests
    interests = db.Column(db.Text)
    preferred_domains = db.Column(db.Text)
    
    # Goals
    short_term_goals = db.Column(db.Text)
    long_term_goals = db.Column(db.Text)
    
    # Assessment scores
    analytical_score = db.Column(db.Float, default=0)
    creative_score = db.Column(db.Float, default=0)
    leadership_score = db.Column(db.Float, default=0)
    technical_score = db.Column(db.Float, default=0)
    communication_score = db.Column(db.Float, default=0)

class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assessment_type = db.Column(db.String(50))  # skills, interests, personality
    responses = db.Column(db.Text)  # JSON stored responses
    scores = db.Column(db.Text)  # JSON stored scores
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

class Recommendation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    career_path = db.Column(db.String(200))
    match_score = db.Column(db.Float)
    reasons = db.Column(db.Text)
    skill_gaps = db.Column(db.Text)
    roadmap = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Career(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    domain = db.Column(db.String(100))
    description = db.Column(db.Text)
    required_skills = db.Column(db.Text)
    education_requirements = db.Column(db.Text)
    salary_range = db.Column(db.String(100))
    growth_outlook = db.Column(db.String(50))
    related_roles = db.Column(db.Text)