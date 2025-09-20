# -*- coding: utf-8 -*-
"""
Enhanced Recommendations Module
Features:
- Course recommendations based on subjects and location
- College recommendations with detailed information
- Career path suggestions
- Performance-based recommendations
- Integration with performance analysis
"""

import os
import json
import requests
from typing import List, Dict, Tuple, Optional

class EnhancedRecommendations:
    def __init__(self):
        self.course_database = {
            "Mathematics": {
                "online": [
                    {"name": "Calculus I", "platform": "Coursera", "instructor": "University of Pennsylvania", "rating": 4.7, "duration": "8 weeks"},
                    {"name": "Linear Algebra", "platform": "edX", "instructor": "MIT", "rating": 4.8, "duration": "12 weeks"},
                    {"name": "Statistics and Probability", "platform": "Khan Academy", "instructor": "Khan Academy", "rating": 4.6, "duration": "Self-paced"},
                    {"name": "Advanced Mathematics", "platform": "Udemy", "instructor": "Dr. John Smith", "rating": 4.5, "duration": "15 hours"},
                    {"name": "Mathematical Thinking", "platform": "Coursera", "instructor": "Stanford University", "rating": 4.9, "duration": "10 weeks"}
                ],
                "offline": [
                    {"name": "Local Math Academy", "location": "Delhi", "rating": 4.3, "duration": "3 months"},
                    {"name": "Mathematics Excellence Center", "location": "Mumbai", "rating": 4.4, "duration": "6 months"},
                    {"name": "Advanced Math Institute", "location": "Bangalore", "rating": 4.6, "duration": "4 months"}
                ]
            },
            "English": {
                "online": [
                    {"name": "English for Academic Purposes", "platform": "Coursera", "instructor": "University of California", "rating": 4.6, "duration": "8 weeks"},
                    {"name": "Business English", "platform": "edX", "instructor": "Harvard University", "rating": 4.7, "duration": "10 weeks"},
                    {"name": "Spoken English Mastery", "platform": "Udemy", "instructor": "Sarah Johnson", "rating": 4.5, "duration": "12 hours"},
                    {"name": "English Grammar", "platform": "Khan Academy", "instructor": "Khan Academy", "rating": 4.4, "duration": "Self-paced"},
                    {"name": "IELTS Preparation", "platform": "Coursera", "instructor": "British Council", "rating": 4.8, "duration": "12 weeks"}
                ],
                "offline": [
                    {"name": "City English Center", "location": "Delhi", "rating": 4.2, "duration": "4 months"},
                    {"name": "English Language Institute", "location": "Mumbai", "rating": 4.3, "duration": "6 months"},
                    {"name": "Spoken English Academy", "location": "Bangalore", "rating": 4.5, "duration": "3 months"}
                ]
            },
            "Science": {
                "online": [
                    {"name": "Introduction to Physics", "platform": "Khan Academy", "instructor": "Khan Academy", "rating": 4.7, "duration": "Self-paced"},
                    {"name": "Chemistry Fundamentals", "platform": "Coursera", "instructor": "University of Illinois", "rating": 4.6, "duration": "10 weeks"},
                    {"name": "Biology for Beginners", "platform": "edX", "instructor": "MIT", "rating": 4.8, "duration": "12 weeks"},
                    {"name": "Computer Science Principles", "platform": "Coursera", "instructor": "Stanford University", "rating": 4.9, "duration": "14 weeks"},
                    {"name": "Environmental Science", "platform": "Udemy", "instructor": "Dr. Emily Brown", "rating": 4.4, "duration": "8 hours"}
                ],
                "offline": [
                    {"name": "Science Institute", "location": "Delhi", "rating": 4.4, "duration": "6 months"},
                    {"name": "Physics Lab Center", "location": "Mumbai", "rating": 4.5, "duration": "4 months"},
                    {"name": "Chemistry Academy", "location": "Bangalore", "rating": 4.3, "duration": "5 months"}
                ]
            },
            "Computer Science": {
                "online": [
                    {"name": "Python Programming", "platform": "Coursera", "instructor": "University of Michigan", "rating": 4.8, "duration": "10 weeks"},
                    {"name": "Data Structures and Algorithms", "platform": "edX", "instructor": "UC San Diego", "rating": 4.9, "duration": "12 weeks"},
                    {"name": "Web Development", "platform": "Udemy", "instructor": "Angela Yu", "rating": 4.7, "duration": "44 hours"},
                    {"name": "Machine Learning", "platform": "Coursera", "instructor": "Stanford University", "rating": 4.9, "duration": "11 weeks"},
                    {"name": "Database Management", "platform": "edX", "instructor": "MIT", "rating": 4.6, "duration": "8 weeks"}
                ],
                "offline": [
                    {"name": "Coding Bootcamp", "location": "Delhi", "rating": 4.6, "duration": "6 months"},
                    {"name": "Software Development Institute", "location": "Mumbai", "rating": 4.5, "duration": "8 months"},
                    {"name": "Tech Academy", "location": "Bangalore", "rating": 4.7, "duration": "5 months"}
                ]
            }
        }
        
        self.college_database = {
            "IIT Delhi": {
                "type": "IIT", 
                "rating": 4.8, 
                "fees_range": "₹2.5L/year", 
                "admission_process": "JEE Advanced",
                "specializations": ["Computer Science", "Engineering", "Mathematics"],
                "cities": ["delhi"]
            },
            "Delhi University": {
                "type": "Government", 
                "rating": 4.5, 
                "fees_range": "₹50K/year", 
                "admission_process": "CUET",
                "specializations": ["Arts", "Science", "Commerce"],
                "cities": ["delhi"]
            },
            "NSIT Delhi": {
                "type": "Government", 
                "rating": 4.4, 
                "fees_range": "₹2L/year", 
                "admission_process": "JEE Main",
                "specializations": ["Computer Science", "Engineering"],
                "cities": ["delhi"]
            },
            "DTU Delhi": {
                "type": "Government", 
                "rating": 4.6, 
                "fees_range": "₹2.2L/year", 
                "admission_process": "JEE Main",
                "specializations": ["Engineering", "Technology"],
                "cities": ["delhi"]
            },
            "IIT Bombay": {
                "type": "IIT", 
                "rating": 4.9, 
                "fees_range": "₹2.5L/year", 
                "admission_process": "JEE Advanced",
                "specializations": ["Computer Science", "Engineering", "Mathematics"],
                "cities": ["mumbai"]
            },
            "Mumbai University": {
                "type": "Government", 
                "rating": 4.4, 
                "fees_range": "₹45K/year", 
                "admission_process": "MU CET",
                "specializations": ["Arts", "Science", "Commerce"],
                "cities": ["mumbai"]
            },
            "SPIT Mumbai": {
                "type": "Private", 
                "rating": 4.5, 
                "fees_range": "₹2.1L/year", 
                "admission_process": "MHT CET",
                "specializations": ["Engineering", "Technology"],
                "cities": ["mumbai"]
            },
            "VJTI Mumbai": {
                "type": "Government", 
                "rating": 4.3, 
                "fees_range": "₹1.8L/year", 
                "admission_process": "MHT CET",
                "specializations": ["Engineering", "Technology"],
                "cities": ["mumbai"]
            },
            "IISc Bangalore": {
                "type": "Government", 
                "rating": 4.9, 
                "fees_range": "₹3L/year", 
                "admission_process": "IISc Entrance",
                "specializations": ["Research", "Science", "Engineering"],
                "cities": ["bangalore"]
            },
            "RV College Bangalore": {
                "type": "Private", 
                "rating": 4.5, 
                "fees_range": "₹2.3L/year", 
                "admission_process": "KCET",
                "specializations": ["Engineering", "Technology"],
                "cities": ["bangalore"]
            },
            "BMSCE Bangalore": {
                "type": "Private", 
                "rating": 4.4, 
                "fees_range": "₹2.1L/year", 
                "admission_process": "KCET",
                "specializations": ["Engineering", "Technology"],
                "cities": ["bangalore"]
            },
            "Christ University Bangalore": {
                "type": "Deemed", 
                "rating": 4.6, 
                "fees_range": "₹80K/year", 
                "admission_process": "Christ Entrance",
                "specializations": ["Arts", "Science", "Commerce", "Engineering"],
                "cities": ["bangalore"]
            }
        }
        
        self.career_paths = {
            "Mathematics": ["Data Scientist", "Actuary", "Financial Analyst", "Statistician", "Research Analyst"],
            "English": ["Content Writer", "Journalist", "Teacher", "Translator", "Marketing Specialist"],
            "Science": ["Research Scientist", "Lab Technician", "Environmental Consultant", "Science Teacher", "Medical Professional"],
            "Computer Science": ["Software Engineer", "Data Analyst", "Web Developer", "System Administrator", "AI/ML Engineer"]
        }

    def suggest_courses(self, subjects: List[str], city: Optional[str] = None, 
                       performance_scores: Optional[Dict[str, int]] = None) -> List[Dict]:
        """
        Suggest courses based on subjects, location, and performance
        
        Args:
            subjects: List of subjects to find courses for
            city: City for offline course recommendations
            performance_scores: Dictionary of subject scores for personalized recommendations
        
        Returns:
            List of course recommendations
        """
        suggestions = []
        
        for subject in subjects:
            if subject in self.course_database:
                subject_data = self.course_database[subject]
                
                # Add online courses
                for course in subject_data["online"]:
                    suggestions.append({
                        "subject": subject,
                        "name": course["name"],
                        "platform": course["platform"],
                        "instructor": course["instructor"],
                        "rating": course["rating"],
                        "duration": course["duration"],
                        "type": "online",
                        "location": "Online"
                    })
                
                # Add offline courses if city is specified
                if city:
                    for course in subject_data["offline"]:
                        if city.lower() in course["location"].lower():
                            suggestions.append({
                                "subject": subject,
                                "name": course["name"],
                                "platform": "Offline",
                                "instructor": "Local Institute",
                                "rating": course["rating"],
                                "duration": course["duration"],
                                "type": "offline",
                                "location": course["location"]
                            })
        
        # Sort by rating (highest first)
        suggestions.sort(key=lambda x: x["rating"], reverse=True)
        
        # Personalize based on performance if available
        if performance_scores:
            suggestions = self._personalize_recommendations(suggestions, performance_scores)
        
        return suggestions[:10]  # Return top 10 recommendations

    def suggest_colleges(self, city: str, preferred_subjects: Optional[List[str]] = None, performance_scores: Optional[Dict[str, int]] = None) -> List[Dict]:
        """Suggest colleges based on city, subjects, and performance with eligibility"""
        if not city:
            return [{"error": "City is required"}]
        matching_colleges = []
        
        # Get colleges for the city - now using the new dictionary structure
        for college_name, college_info in self.college_database.items():
            # Check if college is in the requested city
            if city.lower() in [c.lower() for c in college_info["cities"]]:
                # Check if college offers preferred subjects
                if preferred_subjects:
                    subject_match = any(subj.lower() in [s.lower() for s in college_info["specializations"]] 
                                      for subj in preferred_subjects)
                    if not subject_match:
                        continue
                
                # Calculate average performance if scores provided
                avg_performance = 0
                if performance_scores:
                    scores = list(performance_scores.values())
                    avg_performance = sum(scores) / len(scores) if scores else 0
                
                # Determine eligibility based on performance
                min_required = 60
                if college_info["rating"] >= 4.5:
                    min_required = 85
                elif college_info["rating"] >= 4.0:
                    min_required = 75
                
                eligibility = "Eligible" if avg_performance >= min_required else "Not Eligible"
                improvement_needed = max(0, min_required - avg_performance) if avg_performance < min_required else 0
                
                # Add college with enhanced info
                college_data = {
                    "name": college_name,
                    "type": college_info["type"],
                    "rating": college_info["rating"],
                    "fees": college_info["fees_range"],
                    "admission": college_info["admission_process"],
                    "specializations": college_info["specializations"],
                    "eligibility": eligibility,
                    "min_required_percentage": min_required,
                    "your_percentage": avg_performance,
                    "improvement_needed": improvement_needed,
                    "application_deadline": "March 2024",  # Default deadline
                    "entrance_exams": [college_info["admission_process"]]
                }
                
                matching_colleges.append(college_data)
        
        # Sort by eligibility first, then by rating
        matching_colleges.sort(key=lambda x: (x["eligibility"] == "Eligible", x["rating"]), reverse=True)
        
        return matching_colleges[:15]  # Return top 15
    
    def _get_application_deadline(self, college_type: str) -> str:
        """Get typical application deadlines"""
        deadlines = {
            "IIT": "October 2025",
            "NIT": "November 2025", 
            "Government": "December 2025",
            "Private": "January 2026",
            "Deemed": "February 2026"
        }
        return deadlines.get(college_type, "Check college website")
    
    def _get_entrance_exams(self, college_type: str) -> List[str]:
        """Get required entrance exams"""
        exams = {
            "IIT": ["JEE Advanced", "JEE Main"],
            "NIT": ["JEE Main"],
            "Government": ["State CET", "JEE Main"],
            "Private": ["College Entrance Test", "Management Quota"],
            "Deemed": ["NEET", "College Specific Test"]
        }
        return exams.get(college_type, ["Direct Admission"])
    
    def suggest_online_courses(self, field: str, performance_scores: Optional[Dict[str, int]] = None) -> List[Dict]:
        """Suggest online courses based on field and performance"""
        online_courses = {
            "Computer Science": [
                {"name": "Full Stack Web Development", "platform": "Coursera", "duration": "6 months", "level": "Beginner", "price": "₹3,999/month", "certification": "Yes"},
                {"name": "Data Science with Python", "platform": "edX", "duration": "4 months", "level": "Intermediate", "price": "₹2,999/month", "certification": "Yes"},
                {"name": "Machine Learning Specialization", "platform": "Coursera", "duration": "3 months", "level": "Advanced", "price": "₹4,999/month", "certification": "Yes"},
                {"name": "Cloud Computing AWS", "platform": "Udemy", "duration": "2 months", "level": "Intermediate", "price": "₹1,999 one-time", "certification": "Yes"}
            ],
            "Engineering": [
                {"name": "AutoCAD Mechanical Design", "platform": "Udemy", "duration": "3 months", "level": "Beginner", "price": "₹2,499 one-time", "certification": "Yes"},
                {"name": "Project Management Professional", "platform": "Coursera", "duration": "4 months", "level": "Intermediate", "price": "₹3,999/month", "certification": "Yes"},
                {"name": "Robotics and Automation", "platform": "edX", "duration": "5 months", "level": "Advanced", "price": "₹4,499/month", "certification": "Yes"}
            ],
            "Business": [
                {"name": "Digital Marketing", "platform": "Google Skillshop", "duration": "2 months", "level": "Beginner", "price": "Free", "certification": "Yes"},
                {"name": "Financial Analysis", "platform": "Coursera", "duration": "3 months", "level": "Intermediate", "price": "₹3,499/month", "certification": "Yes"},
                {"name": "MBA Essentials", "platform": "edX", "duration": "6 months", "level": "Advanced", "price": "₹5,999/month", "certification": "Yes"}
            ],
            "Science": [
                {"name": "Data Analysis with R", "platform": "Coursera", "duration": "4 months", "level": "Intermediate", "price": "₹2,999/month", "certification": "Yes"},
                {"name": "Biotechnology Fundamentals", "platform": "edX", "duration": "3 months", "level": "Beginner", "price": "₹1,999/month", "certification": "Yes"},
                {"name": "Research Methodology", "platform": "Udemy", "duration": "2 months", "level": "Intermediate", "price": "₹1,499 one-time", "certification": "Yes"}
            ]
        }
        
        # Get courses for the field
        field_courses = online_courses.get(field, online_courses["Computer Science"])
        
        # Adjust recommendations based on performance
        if performance_scores:
            avg_score = sum(performance_scores.values()) / len(performance_scores.values())
            if avg_score >= 85:
                # High performers get advanced courses
                recommended_courses = [course for course in field_courses if course["level"] in ["Advanced", "Intermediate"]]
            elif avg_score >= 70:
                # Average performers get intermediate courses
                recommended_courses = [course for course in field_courses if course["level"] in ["Intermediate", "Beginner"]]
            else:
                # Lower performers get beginner courses
                recommended_courses = [course for course in field_courses if course["level"] == "Beginner"]
        else:
            recommended_courses = field_courses
        
        return recommended_courses

    def suggest_career_paths(self, subjects: List[str], performance_scores: Optional[Dict[str, int]] = None) -> List[str]:
        """
        Suggest career paths based on subjects and performance
        
        Args:
            subjects: List of subjects
            performance_scores: Dictionary of subject scores
        
        Returns:
            List of career path suggestions
        """
        career_suggestions = []
        
        for subject in subjects:
            if subject in self.career_paths:
                career_suggestions.extend(self.career_paths[subject])
        
        # Remove duplicates while preserving order
        unique_careers = []
        seen = set()
        for career in career_suggestions:
            if career not in seen:
                unique_careers.append(career)
                seen.add(career)
        
        return unique_careers[:5]  # Return top 5 career suggestions

    def _personalize_recommendations(self, suggestions: List[Dict], 
                                   performance_scores: Dict[str, int]) -> List[Dict]:
        """
        Personalize recommendations based on performance scores
        """
        # Simple personalization: boost recommendations for subjects with lower scores
        for suggestion in suggestions:
            subject = suggestion["subject"]
            if subject in performance_scores:
                score = performance_scores[subject]
                # Boost rating for subjects with lower scores (needs more help)
                if score < 70:
                    suggestion["rating"] += 0.2
                elif score < 85:
                    suggestion["rating"] += 0.1
        
        # Re-sort by adjusted ratings
        suggestions.sort(key=lambda x: x["rating"], reverse=True)
        return suggestions

    def get_comprehensive_recommendations(self, subjects: List[str], city: str, 
                                        performance_scores: Optional[Dict[str, int]] = None) -> Dict:
        """
        Get comprehensive recommendations including courses, colleges, and career paths
        
        Args:
            subjects: List of subjects
            city: City for location-based recommendations
            performance_scores: Dictionary of subject scores
        
        Returns:
            Dictionary containing all recommendations
        """
        return {
            "courses": self.suggest_courses(subjects, city, performance_scores),
            "colleges": self.suggest_colleges(city, subjects),
            "career_paths": self.suggest_career_paths(subjects, performance_scores),
            "summary": {
                "total_courses": len(self.suggest_courses(subjects, city, performance_scores)),
                "total_colleges": len(self.suggest_colleges(city, subjects)),
                "total_careers": len(self.suggest_career_paths(subjects, performance_scores))
            }
        }

# Legacy functions for backward compatibility
def suggest_courses(subjects, city=None):
    """Legacy function for backward compatibility"""
    recommender = EnhancedRecommendations()
    return recommender.suggest_courses(subjects, city)

def suggest_colleges(city):
    """Legacy function for backward compatibility"""
    recommender = EnhancedRecommendations()
    colleges = recommender.suggest_colleges(city)
    return colleges

def main():
    """Main function to demonstrate recommendations"""
    recommender = EnhancedRecommendations()
    
    # Example usage
    subjects = ["Mathematics", "Computer Science"]
    city = "Delhi"
    performance_scores = {"Mathematics": 75, "Computer Science": 88}
    
    print("=== ENHANCED RECOMMENDATIONS SYSTEM ===")
    print(f"Subjects: {subjects}")
    print(f"City: {city}")
    print(f"Performance: {performance_scores}")
    print()
    
    # Get comprehensive recommendations
    recommendations = recommender.get_comprehensive_recommendations(subjects, city, performance_scores)
    
    print("COURSE RECOMMENDATIONS:")
    print("-" * 40)
    for i, course in enumerate(recommendations["courses"][:5], 1):
        print(f"{i}. {course['name']} ({course['platform']})")
        print(f"   Instructor: {course['instructor']}")
        print(f"   Rating: {course['rating']} | Duration: {course['duration']}")
        print(f"   Type: {course['type']} | Location: {course['location']}")
        print()
    
    print("COLLEGE RECOMMENDATIONS:")
    print("-" * 40)
    for i, college in enumerate(recommendations["colleges"][:5], 1):
        print(f"{i}. {college['name']}")
        print(f"   Type: {college['type']} | Rating: {college['rating']}")
        print(f"   Fees: {college['fees']} | Admission: {college['admission']}")
        print()
    
    print("CAREER PATH SUGGESTIONS:")
    print("-" * 40)
    for i, career in enumerate(recommendations["career_paths"], 1):
        print(f"{i}. {career}")
    
    print(f"\nSummary: {recommendations['summary']['total_courses']} courses, "
          f"{recommendations['summary']['total_colleges']} colleges, "
          f"{recommendations['summary']['total_careers']} career paths found.")

# For testing
if __name__ == "__main__":
    main()