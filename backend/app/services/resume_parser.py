"""
LLM-based resume parsing service.
Converts raw resume text into structured JSON using GPT-4o.
"""

import json
from openai import OpenAI
from ..models import ParsedResume, SeniorityLevel
from ..config import get_settings


class ResumeParser:
    """Service for parsing resumes using LLM."""
    
    def __init__(self):
        """Initialize the resume parser with OpenAI client."""
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.model_name
    
    def parse_resume(self, resume_text: str) -> ParsedResume:
        """
        Parse resume text into structured data using LLM.
        
        Args:
            resume_text: Raw text extracted from resume
            
        Returns:
            ParsedResume object with structured data
            
        Raises:
            Exception: If parsing fails
        """
        try:
            system_prompt = """You are an expert resume parser. Your task is to extract structured information from resume text.

Extract the following information and return it as valid JSON:
- name: Full name of the candidate
- total_experience_years: Total years of professional experience (as a number, e.g., 3.5)
- current_role: Current or most recent job title
- skills: List of technical and soft skills
- tools: List of tools, technologies, frameworks, and programming languages
- domains: List of industry domains and areas of expertise
- education: List of educational qualifications (degree, institution)
- location_preference: Preferred work location if mentioned, otherwise empty string
- seniority_level: One of "junior" (0-2 years), "mid" (2-5 years), or "senior" (5+ years)

Be accurate and thorough. If information is not available, use appropriate defaults (empty lists, empty strings, or best estimate).

Return ONLY valid JSON, no additional text."""

            user_prompt = f"""Parse this resume and extract structured information:

{resume_text}

Return the data as JSON with this exact structure:
{{
  "name": "",
  "total_experience_years": 0,
  "current_role": "",
  "skills": [],
  "tools": [],
  "domains": [],
  "education": [],
  "location_preference": "",
  "seniority_level": "junior|mid|senior"
}}"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            # Parse the JSON response
            parsed_data = json.loads(response.choices[0].message.content)
            
            # Validate and create ParsedResume object
            resume = ParsedResume(**parsed_data)
            
            return resume
        
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse LLM response as JSON: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to parse resume with LLM: {str(e)}")


# Global instance
resume_parser = ResumeParser()
