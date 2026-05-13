import json
import openai
import os

class SkillsAnalyzer:
    def __init__(self, api_key=None):
        self.api_key = api_key

    def analyze_gap(self, student_profile, job_requirements):
        """
        Analyzes the gap between student profile and job requirements.
        Returns a dictionary with readiness score, missing skills, and learning path.
        """
        if not self.api_key:
            return self._mock_analysis(student_profile, job_requirements)
        
        try:
            # Construct prompt
            prompt = self._create_prompt(student_profile, job_requirements)
            
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert career counselor and engineering skills analyzer. Analyze the gap between a student's profile and job requirements. Output JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={ "type": "json_object" }
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            print(f"Error using LLM: {e}")
            # If API call fails, return mock data with error message
            mock_data = self._mock_analysis(student_profile, job_requirements)
            mock_data["analysis_summary"] = f"Error calling API: {str(e)}. Showing mock data instead."
            return mock_data

    def _create_prompt(self, student, job):
        return f"""
        Analyze the skills gap for the following student applying for the role of {job.get('Role', 'Target Role')}.

        Student Profile:
        - CGPA: {student.get('CGPA', 'N/A')}
        - Coursework: {student.get('Coursework', 'N/A')}
        - Certifications: {student.get('Certifications', 'N/A')}
        - Projects: {student.get('Projects', 'N/A')}
        - Internships: {student.get('Internships', 'N/A')}

        Job Requirements:
        - Required Skills: {job.get('Required Skills', 'N/A')}
        - Minimum CGPA: {job.get('Minimum CGPA', 'N/A')}
        - Preferred Certifications: {job.get('Preferred Certifications', 'N/A')}

        Please provide a JSON output with the following keys:
        - "readiness_score": (integer 0-100)
        - "missing_competencies": (list of strings)
        - "recommended_learning_path": (list of objects with "topic", "type" (Course/Project/Certification), and "description")
        - "analysis_summary": (short text summary)
        """

    def _mock_analysis(self, student, job):
        # Fallback if no API key
        
        # Simple heuristic for readiness score
        required_skills = [s.strip().lower() for s in str(job.get('Required Skills', '')).split(',')]
        student_skills = (
            str(student.get('Coursework', '')) + " " + 
            str(student.get('Certifications', '')) + " " + 
            str(student.get('Projects', ''))
        ).lower()
        
        matches = [skill for skill in required_skills if skill in student_skills]
        
        if required_skills:
            score = int((len(matches) / len(required_skills)) * 100)
        else:
            score = 50 # Default if no skills listed
            
        # Adjust score based on CGPA
        try:
            student_cgpa = float(student.get('CGPA', 0))
            min_cgpa = float(job.get('Minimum CGPA', 0))
            if student_cgpa >= min_cgpa:
                score = min(100, score + 10)
            else:
                score = max(0, score - 10)
        except:
            pass
            
        # Determine missing skills
        missing = [skill.title() for skill in required_skills if skill not in student_skills]
        matched = [skill.title() for skill in matches]
        
        if not missing:
            missing = ["Advanced Application of Skills"]

        return {
            "readiness_score": score,
            "missing_competencies": missing,
            "matched_skills": matched,
            "recommended_learning_path": [
                {"topic": f"Master {missing[0] if missing else 'Advanced Skills'}", "type": "Course", "description": f"Take a specialized course in {missing[0] if missing else 'advanced topics'}."},
                {"topic": "Portfolio Project", "type": "Project", "description": "Build a project that explicitly uses the missing skills."},
                {"topic": "Certification", "type": "Certification", "description": "Obtain a relevant certification."}
            ],
            "action_plan": [
                "Enroll in recommended courses to build foundational knowledge.",
                "Apply skills in a hands-on project to demonstrate competency.",
                "Obtain certifications to validate your expertise to employers."
            ],
            "analysis_summary": f"Based on a keyword match, you possess {len(matches)} out of {len(required_skills)} required skills. Your CGPA is also considered in this score. (Mock Analysis)"
        }
