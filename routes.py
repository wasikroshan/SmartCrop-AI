from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, UserProfile, Assessment, Recommendation
from app.recommendation_engine import CareerRecommendationEngine
from app.skill_analyzer import SkillAnalyzer, AssessmentEngine
from app.nlp_processor import NLPProcessor
import json

main = Blueprint('main', __name__)

# Initialize engines
recommendation_engine = CareerRecommendationEngine()
skill_analyzer = SkillAnalyzer()
assessment_engine = AssessmentEngine()
nlp_processor = NLPProcessor()

@main.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@main.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        education_level = request.form.get('education_level')
        field_of_study = request.form.get('field_of_study')
        
        # Check if user exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('main.register'))
        
        # Create new user
        user = User(
            username=username,
            email=email,
            education_level=education_level,
            field_of_study=field_of_study
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Create empty profile
        profile = UserProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('main.login'))
    
    return render_template('register.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

@main.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    # Get user's latest recommendations
    recommendations = Recommendation.query.filter_by(user_id=current_user.id)\
                                          .order_by(Recommendation.created_at.desc())\
                                          .limit(5).all()
    
    return render_template('dashboard.html', 
                         user=current_user,
                         recommendations=recommendations)

@main.route('/assessment', methods=['GET', 'POST'])
@login_required
def assessment():
    """Skill and interest assessment"""
    if request.method == 'POST':
        # Process assessment responses
        skill_responses = request.form.getlist('skill_responses')
        interest_responses = request.form.getlist('interest_responses')
        
        # Parse responses
        skill_data = []
        for response in skill_responses:
            parts = response.split(':')
            skill_data.append({
                'question_id': int(parts[0]),
                'answer_index': int(parts[1])
            })
        
        # Calculate scores
        skill_scores = assessment_engine.calculate_scores(skill_data, 'skills')
        
        # Update user profile
        profile = current_user.profile
        if profile:
            profile.analytical_score = skill_scores.get('analytical', 0)
            profile.technical_score = skill_scores.get('technical', 0)
            profile.communication_score = skill_scores.get('communication', 0)
            db.session.commit()
        
        # Save assessment
        assessment_record = Assessment(
            user_id=current_user.id,
            assessment_type='comprehensive',
            responses=json.dumps({'skills': skill_data}),
            scores=json.dumps(skill_scores)
        )
        db.session.add(assessment_record)
        db.session.commit()
        
        flash('Assessment completed!', 'success')
        return redirect(url_for('main.get_recommendations'))
    
    # Get assessment questions
    skill_questions = assessment_engine.get_questions('skills')
    interest_questions = assessment_engine.get_questions('interests')
    
    return render_template('assessment.html',
                         skill_questions=skill_questions,
                         interest_questions=interest_questions)

@main.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management"""
    if request.method == 'POST':
        # Update profile
        profile = current_user.profile
        if not profile:
            profile = UserProfile(user_id=current_user.id)
            db.session.add(profile)
        
        profile.technical_skills = request.form.get('technical_skills', '')
        profile.soft_skills = request.form.get('soft_skills', '')
        profile.interests = request.form.get('interests', '')
        profile.preferred_domains = request.form.get('preferred_domains', '')
        profile.short_term_goals = request.form.get('short_term_goals', '')
        profile.long_term_goals = request.form.get('long_term_goals', '')
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('main.profile'))
    
    return render_template('profile.html', user=current_user)

@main.route('/recommendations')
@login_required
def get_recommendations():
    """Get career recommendations"""
    profile = current_user.profile
    
    # Build user profile for recommendation engine
    user_profile_data = {
        'skills': profile.technical_skills.split(',') if profile and profile.technical_skills else [],
        'interests': profile.interests.split(',') if profile and profile.interests else [],
        'preferred_domains': profile.preferred_domains.split(',') if profile and profile.preferred_domains else [],
        'goals': profile.long_term_goals if profile else '',
        'education_level': current_user.education_level or '',
        'prefers_high_growth': True
    }
    
    # Add skill scores
    if profile:
        user_profile_data['skill_scores'] = {
            'analytical': profile.analytical_score,
            'technical': profile.technical_score,
            'communication': profile.communication_score
        }
    
    # Get recommendations
    recommendations = recommendation_engine.get_recommendations(user_profile_data, top_n=5)
    
    # Save recommendations to database
    for rec in recommendations:
        db_rec = Recommendation(
            user_id=current_user.id,
            career_path=rec['career']['title'],
            match_score=rec['match_score'],
            reasons=json.dumps(rec['reasons']),
            skill_gaps=json.dumps(rec['skill_gaps']),
            roadmap=json.dumps(rec['roadmap'])
        )
        db.session.add(db_rec)
    db.session.commit()
    
    return render_template('recommendations.html', recommendations=recommendations)

@main.route('/roadmap/<int:career_id>')
@login_required
def roadmap(career_id):
    """Display learning roadmap for a specific career"""
    career = recommendation_engine.get_career_by_id(career_id)
    
    if not career:
        flash('Career not found', 'error')
        return redirect(url_for('main.dashboard'))
    
    # Get skill analysis
    user_skills = []
    if current_user.profile and current_user.profile.technical_skills:
        user_skills = current_user.profile.technical_skills.split(',')
    
    skill_analysis = skill_analyzer.analyze_skills(user_skills, career)
    
    return render_template('roadmap.html', 
                         career=career,
                         skill_analysis=skill_analysis)

@main.route('/chat', methods=['POST'])
@login_required
def chat():
    """Handle chat/NLP queries"""
    data = request.get_json()
    query = data.get('query', '')
    
    if not query:
        return jsonify({'error': 'No query provided'}), 400
    
    # Process query
    processed = nlp_processor.process_query(query)
    
    # Generate response
    response = nlp_processor.generate_response(processed, recommendation_engine)
    
    return jsonify(response)

@main.route('/api/careers')
def api_careers():
    """API endpoint to get all careers"""
    domains = recommendation_engine.get_all_domains()
    careers_by_domain = {}
    
    for domain in domains:
        careers_by_domain[domain] = [
            {'id': c['id'], 'title': c['title'], 'growth': c['growth_outlook']}
            for c in recommendation_engine.get_careers_by_domain(domain)
        ]
    
    return jsonify(careers_by_domain)

@main.route('/api/skills/<int:career_id>')
def api_skills(career_id):
    """API endpoint to get skills for a career"""
    career = recommendation_engine.get_career_by_id(career_id)
    if career:
        return jsonify(career['required_skills'])
    return jsonify({'error': 'Career not found'}), 404