import json
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

class CareerRecommendationEngine:
    def __init__(self, careers_file='data/careers.json'):
        with open(careers_file, 'r') as f:
            self.data = json.load(f)
        self.careers = self.data['careers']
        self.vectorizer = TfidfVectorizer()
        self._prepare_career_vectors()
    
    def _prepare_career_vectors(self):
        """Prepare TF-IDF vectors for career matching"""
        career_texts = []
        for career in self.careers:
            # Combine all skills and domain into text
            skills = career['required_skills']['technical'] + career['required_skills']['soft']
            text = f"{career['domain']} {' '.join(skills)} {career['description']}"
            career_texts.append(text.lower())
        
        self.career_vectors = self.vectorizer.fit_transform(career_texts)
    
    def get_recommendations(self, user_profile, top_n=5):
        """
        Generate career recommendations based on user profile
        
        Args:
            user_profile: dict containing user's skills, interests, goals
            top_n: number of recommendations to return
        
        Returns:
            list of career recommendations with scores and reasons
        """
        # Create user profile text
        user_skills = user_profile.get('skills', [])
        user_interests = user_profile.get('interests', [])
        user_goals = user_profile.get('goals', '')
        
        user_text = f"{' '.join(user_skills)} {' '.join(user_interests)} {user_goals}".lower()
        
        # Transform user profile to vector
        user_vector = self.vectorizer.transform([user_text])
        
        # Calculate similarity scores
        similarities = cosine_similarity(user_vector, self.career_vectors)[0]
        
        # Apply additional scoring factors
        final_scores = self._apply_scoring_factors(similarities, user_profile)
        
        # Get top recommendations
        top_indices = np.argsort(final_scores)[::-1][:top_n]
        
        recommendations = []
        for idx in top_indices:
            career = self.careers[idx]
            score = final_scores[idx]
            
            # Generate reasons for recommendation
            reasons = self._generate_reasons(career, user_profile, score)
            
            # Identify skill gaps
            skill_gaps = self._identify_skill_gaps(career, user_profile)
            
            recommendations.append({
                'career': career,
                'match_score': round(score * 100, 2),
                'reasons': reasons,
                'skill_gaps': skill_gaps,
                'roadmap': career.get('learning_path', [])
            })
        
        return recommendations
    
    def _apply_scoring_factors(self, base_scores, user_profile):
        """Apply additional factors to base similarity scores"""
        adjusted_scores = base_scores.copy()
        
        # Factor 1: Education match
        user_education = user_profile.get('education_level', '').lower()
        for i, career in enumerate(self.careers):
            edu_requirements = ' '.join(career.get('education', [])).lower()
            if 'b.tech' in user_education or 'b.e' in user_education:
                if 'b.tech' in edu_requirements or 'b.e' in edu_requirements:
                    adjusted_scores[i] *= 1.1
        
        # Factor 2: Growth outlook preference
        user_prefers_growth = user_profile.get('prefers_high_growth', False)
        if user_prefers_growth:
            for i, career in enumerate(self.careers):
                if career.get('growth_outlook', '').lower() in ['high', 'very high']:
                    adjusted_scores[i] *= 1.15
        
        # Factor 3: Domain interest match
        preferred_domains = [d.lower() for d in user_profile.get('preferred_domains', [])]
        for i, career in enumerate(self.careers):
            if career.get('domain', '').lower() in preferred_domains:
                adjusted_scores[i] *= 1.2
        
        # Normalize scores
        max_score = max(adjusted_scores) if max(adjusted_scores) > 0 else 1
        adjusted_scores = adjusted_scores / max_score
        
        return adjusted_scores
    
    def _generate_reasons(self, career, user_profile, score):
        """Generate human-readable reasons for the recommendation"""
        reasons = []
        
        user_skills = set([s.lower() for s in user_profile.get('skills', [])])
        required_skills = set([s.lower() for s in career['required_skills']['technical']])
        
        # Skill match reason
        matching_skills = user_skills.intersection(required_skills)
        if matching_skills:
            reasons.append(f"Your skills in {', '.join(list(matching_skills)[:3])} align with this role")
        
        # Interest match reason
        user_interests = set([i.lower() for i in user_profile.get('interests', [])])
        if career['domain'].lower() in user_interests or any(i in career['description'].lower() for i in user_interests):
            reasons.append(f"This matches your interest in {career['domain']}")
        
        # Growth outlook reason
        if career.get('growth_outlook', '').lower() in ['high', 'very high']:
            reasons.append("This field has strong growth potential")
        
        # Salary reason
        if career.get('salary_range'):
            reasons.append(f"Competitive salary range: {career['salary_range']}")
        
        return reasons if reasons else ["Based on your overall profile analysis"]
    
    def _identify_skill_gaps(self, career, user_profile):
        """Identify skills the user needs to develop"""
        user_skills = set([s.lower() for s in user_profile.get('skills', [])])
        required_technical = set([s.lower() for s in career['required_skills']['technical']])
        required_soft = set([s.lower() for s in career['required_skills']['soft']])
        
        missing_technical = list(required_technical - user_skills)
        missing_soft = list(required_soft - user_skills)
        
        return {
            'technical_gaps': missing_technical,
            'soft_skill_gaps': missing_soft,
            'priority_skills': missing_technical[:3] if missing_technical else missing_soft[:2]
        }
    
    def get_career_by_id(self, career_id):
        """Get a specific career by ID"""
        for career in self.careers:
            if career['id'] == career_id:
                return career
        return None
    
    def get_all_domains(self):
        """Get all available career domains"""
        return self.data.get('domains', [])
    
    def get_careers_by_domain(self, domain):
        """Get all careers in a specific domain"""
        return [c for c in self.careers if c['domain'].lower() == domain.lower()]