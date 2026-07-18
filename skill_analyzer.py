class SkillAnalyzer:
    def __init__(self):
        self.skill_weights = {
            'programming': 0.9,
            'data structures': 0.85,
            'machine learning': 0.9,
            'communication': 0.7,
            'leadership': 0.75,
            'problem solving': 0.85,
            'teamwork': 0.7
        }
    
    def analyze_skills(self, user_skills, target_career):
        """
        Analyze user skills against career requirements
        
        Returns:
            dict with skill analysis results
        """
        required_skills = (
            target_career['required_skills']['technical'] + 
            target_career['required_skills']['soft']
        )
        
        user_skills_lower = [s.lower() for s in user_skills]
        
        # Calculate coverage
        matched = []
        missing = []
        
        for skill in required_skills:
            skill_lower = skill.lower()
            if skill_lower in user_skills_lower or any(skill_lower in us for us in user_skills_lower):
                matched.append(skill)
            else:
                missing.append(skill)
        
        coverage_percentage = (len(matched) / len(required_skills)) * 100 if required_skills else 0
        
        # Prioritize missing skills
        prioritized_missing = self._prioritize_skills(missing, target_career)
        
        # Generate learning recommendations
        learning_recommendations = self._generate_learning_recommendations(prioritized_missing)
        
        return {
            'matched_skills': matched,
            'missing_skills': missing,
            'prioritized_skills': prioritized_missing,
            'coverage_percentage': round(coverage_percentage, 2),
            'readiness_level': self._get_readiness_level(coverage_percentage),
            'learning_recommendations': learning_recommendations,
            'estimated_preparation_time': self._estimate_preparation_time(missing)
        }
    
    def _prioritize_skills(self, missing_skills, career):
        """Prioritize skills based on importance"""
        technical_skills = [s.lower() for s in career['required_skills']['technical']]
        
        high_priority = []
        medium_priority = []
        low_priority = []
        
        for skill in missing_skills:
            skill_lower = skill.lower()
            if skill_lower in technical_skills[:3]:  # First 3 technical skills are most important
                high_priority.append(skill)
            elif skill_lower in technical_skills:
                medium_priority.append(skill)
            else:
                low_priority.append(skill)
        
        return {
            'high': high_priority,
            'medium': medium_priority,
            'low': low_priority
        }
    
    def _get_readiness_level(self, coverage):
        """Determine career readiness level"""
        if coverage >= 80:
            return {'level': 'High', 'message': 'You are well-prepared for this career path'}
        elif coverage >= 60:
            return {'level': 'Medium', 'message': 'You have a good foundation, some skill development needed'}
        elif coverage >= 40:
            return {'level': 'Low', 'message': 'Significant skill development required'}
        else:
            return {'level': 'Beginner', 'message': 'This career requires substantial preparation'}
    
    def _generate_learning_recommendations(self, prioritized_skills):
        """Generate learning resource recommendations"""
        recommendations = []
        
        skill_resources = {
            'programming': ['Codecademy', 'freeCodeCamp', 'LeetCode'],
            'python': ['Python.org tutorials', 'Coursera Python courses', 'Real Python'],
            'machine learning': ['Andrew Ng ML Course', 'Fast.ai', 'Kaggle Learn'],
            'data structures': ['GeeksforGeeks', 'LeetCode', 'HackerRank'],
            'communication': ['Toastmasters', 'LinkedIn Learning', 'Udemy courses'],
            'sql': ['SQLZoo', 'Mode Analytics', 'W3Schools SQL'],
            'networking': ['Cisco Networking Academy', 'CompTIA Network+', 'Practical Networking']
        }
        
        for priority_level, skills in prioritized_skills.items():
            for skill in skills:
                skill_lower = skill.lower()
                resources = skill_resources.get(skill_lower, ['Coursera', 'Udemy', 'YouTube tutorials'])
                recommendations.append({
                    'skill': skill,
                    'priority': priority_level,
                    'resources': resources
                })
        
        return recommendations
    
    def _estimate_preparation_time(self, missing_skills):
        """Estimate time needed to acquire missing skills"""
        # Rough estimation: 2-4 weeks per technical skill, 1-2 weeks per soft skill
        technical_count = len([s for s in missing_skills if s.lower() in 
                              ['programming', 'python', 'java', 'sql', 'machine learning', 
                               'data structures', 'networking', 'cloud']])
        soft_count = len(missing_skills) - technical_count
        
        weeks = (technical_count * 3) + (soft_count * 1.5)
        
        if weeks <= 4:
            return "1-2 months"
        elif weeks <= 12:
            return "3-4 months"
        elif weeks <= 24:
            return "6-8 months"
        else:
            return "8-12 months"


class AssessmentEngine:
    """Engine for conducting skill and interest assessments"""
    
    def __init__(self):
        self.questions = self._load_assessment_questions()
    
    def _load_assessment_questions(self):
        """Load assessment questions"""
        return {
            'skills': [
                {
                    'id': 1,
                    'question': 'How comfortable are you with programming?',
                    'options': ['Never tried', 'Basic understanding', 'Intermediate', 'Advanced'],
                    'skill_category': 'technical',
                    'weights': [0, 0.3, 0.7, 1.0]
                },
                {
                    'id': 2,
                    'question': 'How would you rate your problem-solving abilities?',
                    'options': ['Need improvement', 'Average', 'Good', 'Excellent'],
                    'skill_category': 'analytical',
                    'weights': [0.2, 0.5, 0.75, 1.0]
                },
                {
                    'id': 3,
                    'question': 'How comfortable are you with public speaking?',
                    'options': ['Very uncomfortable', 'Somewhat uncomfortable', 'Comfortable', 'Very comfortable'],
                    'skill_category': 'communication',
                    'weights': [0.2, 0.4, 0.7, 1.0]
                },
                {
                    'id': 4,
                    'question': 'How do you prefer to work?',
                    'options': ['Alone', 'Small team', 'Large team', 'Flexible'],
                    'skill_category': 'teamwork',
                    'weights': [0.3, 0.7, 0.8, 1.0]
                },
                {
                    'id': 5,
                    'question': 'How interested are you in data and statistics?',
                    'options': ['Not interested', 'Slightly interested', 'Interested', 'Very interested'],
                    'skill_category': 'analytical',
                    'weights': [0.1, 0.4, 0.7, 1.0]
                }
            ],
            'interests': [
                {
                    'id': 1,
                    'question': 'Which area interests you the most?',
                    'options': ['Technology & Software', 'Data & Analytics', 'Business & Management', 'Creative & Design'],
                    'domain_mapping': ['Information Technology', 'Data Science & AI', 'Management', 'Design']
                },
                {
                    'id': 2,
                    'question': 'What type of problems do you enjoy solving?',
                    'options': ['Technical/Logical', 'People/Communication', 'Creative/Artistic', 'Strategic/Business'],
                    'trait_mapping': ['technical', 'interpersonal', 'creative', 'strategic']
                },
                {
                    'id': 3,
                    'question': 'What is your preferred work environment?',
                    'options': ['Corporate office', 'Startup', 'Remote/Freelance', 'Research/Academic'],
                    'environment_mapping': ['corporate', 'startup', 'remote', 'research']
                }
            ]
        }
    
    def get_questions(self, assessment_type='skills'):
        """Get questions for a specific assessment type"""
        return self.questions.get(assessment_type, [])
    
    def calculate_scores(self, responses, assessment_type='skills'):
        """Calculate scores based on responses"""
        questions = self.questions.get(assessment_type, [])
        scores = {}
        
        for response in responses:
            question_id = response['question_id']
            answer_index = response['answer_index']
            
            # Find the question
            question = next((q for q in questions if q['id'] == question_id), None)
            if question:
                category = question.get('skill_category', 'general')
                weight = question.get('weights', [0.25, 0.5, 0.75, 1.0])[answer_index]
                
                if category not in scores:
                    scores[category] = []
                scores[category].append(weight)
        
        # Average scores per category
        final_scores = {}
        for category, values in scores.items():
            final_scores[category] = round(sum(values) / len(values) * 100, 2) if values else 0
        
        return final_scores