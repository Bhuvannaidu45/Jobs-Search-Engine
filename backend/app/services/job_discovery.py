"""
Job discovery service using SerpAPI Google Jobs.
Searches for real job postings and matches them to candidate profiles.
"""

import json
import sys
import logging
from typing import List, Dict, Any
from serpapi import GoogleSearch
from openai import OpenAI
from ..models import ParsedResume, JobMatch, SeniorityLevel
from ..config import get_settings

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


class JobDiscoveryService:
    """Service for discovering and matching jobs using SerpAPI Google Jobs + GPT-4o."""
    
    def __init__(self):
        """Initialize the job discovery service."""
        settings = get_settings()
        self.serpapi_key = settings.serpapi_api_key
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.model_name
        self.max_jobs = settings.max_jobs_to_return
    
    def _build_search_query(self, resume: ParsedResume, preferred_roles: List[str] = None) -> str:
        """
        Build an optimized search query based on candidate profile and preferred roles.
        
        Args:
            resume: Parsed resume data
            preferred_roles: Optional list of user-preferred job roles
            
        Returns:
            Search query string
        """
        # Add experience level context with natural language mapping
        # "Principal level" caused 0 results. "Senior" is a safer, broader keyword.
        # We rely on the LLM to filter out non-principal roles from the "Senior" pool.
        years = resume.total_experience_years
        if years < 2:
            experience_context = "Entry level"
        elif years < 5:
            experience_context = "Mid level"
        else:
            # For 5+ years (including 10+, 15+), use "Senior" to ensure we get results
            # The LLM will strictly filter for Principal/Architect roles for high experience
            experience_context = "Senior"

        # Override seniority level if explicit but keep years logic primary
        if not experience_context:
            experience_context = {
                SeniorityLevel.JUNIOR: "Entry level",
                SeniorityLevel.MID: "Mid level",
                SeniorityLevel.SENIOR: "Senior"
            }.get(resume.seniority_level, "")

        # Construction of the final query
        # User requested format: "Principal level (AI Engineer OR AI / ML Architect)"
        
        roles_to_use = []
        if preferred_roles and len(preferred_roles) > 0:
            roles_to_use = [r.strip() for r in preferred_roles if r.strip()]
            print(f"Using user preferred roles: {roles_to_use}")
        else:
            # Fallback to resume role simplification logic
            role = resume.current_role.lower()
            if "gen ai" in role or "generative ai" in role or "llm" in role:
                roles_to_use = ["Generative AI Engineer"]
            elif "ai" in role or "artificial intelligence" in role:
                roles_to_use = ["AI Engineer"]
            elif "ml" in role or "machine learning" in role:
                roles_to_use = ["Machine Learning Engineer"]
            elif "data scientist" in role:
                roles_to_use = ["Data Scientist"]
            elif "data engineer" in role:
                roles_to_use = ["Data Engineer"]
            elif "software" in role or "developer" in role or "engineer" in role:
                roles_to_use = ["Software Engineer"]
            else:
                roles_to_use = [" ".join(resume.current_role.split()[:2])]

        # Build role term with parentheses if multiple roles
        if len(roles_to_use) > 1:
            role_term = f"({' OR '.join(roles_to_use)})"
        else:
            role_term = roles_to_use[0]
            
        # Combine with experience context (dynamic based on years)
        # e.g. "Principal level (AI Engineer OR Data Scientist)"
        if experience_context:
            query = f"{experience_context} {role_term}"
        else:
            query = role_term
        
        print(f"\n{'='*60}")
        print(f"BUILDING SEARCH QUERY")
        print(f"{'='*60}")
        if preferred_roles:
             print(f"User Preferred Roles: {preferred_roles}")
        print(f"Original Role: {resume.current_role}")
        print(f"Role Term Used: {role_term}")
        print(f"Experience Level: {resume.seniority_level} ({resume.total_experience_years} years)")
        print(f"Final Query: {query.strip()}")
        print(f"{'='*60}\n")
        
        return query.strip()
    
    def _search_jobs_with_serpapi(self, query: str, location: str = "India") -> List[Dict[str, Any]]:
        """
        Search for jobs using SerpAPI Google Jobs.
        
        Args:
            query: Search query
            location: Job location
            
        Returns:
            List of job results
        """
        try:
            print(f"\n{'='*60}")
            print(f"SEARCHING JOBS WITH SERPAPI (GOOGLE JOBS)")
            print(f"{'='*60}")
            print(f"Query: {query}")
            print(f"Location: {location}")
            print(f"Initiating search...")
            
            # SerpAPI Google Jobs search
            all_jobs = []
            next_page_token = None
            pages_fetched = 0
            max_pages = 3  # Fetch up to 3 pages (approx 30 jobs)

            while pages_fetched < max_pages:
                print(f"Fetching page {pages_fetched + 1}...")
                
                params = {
                    "engine": "google_jobs",
                    "q": query,
                    "location": location,
                    "api_key": self.serpapi_key,
                    "num": 10,
                    "gl": "in", # Country: India
                    "hl": "en", # Language: English
                }
                
                # Add pagination token if available
                if next_page_token:
                    params["next_page_token"] = next_page_token
                
                try:
                    search = GoogleSearch(params)
                    results = search.get_dict()
                    
                    if "error" in results:
                        print(f"ERROR: SerpAPI returned error: {results['error']}")
                        break
                        
                    page_jobs = results.get("jobs_results", [])
                    # print(f"DEBUG: SerpAPI Response Keys: {list(results.keys())}")
                    
                    if not page_jobs:
                        print(f"No more results found on page {pages_fetched + 1}.")
                        if pages_fetched == 0:
                             print(f"DEBUG: Full Result Dump (Page 1): {str(results)[:500]}...") # Truncate log
                        break
                        
                    all_jobs.extend(page_jobs)
                    print(f"Found {len(page_jobs)} jobs on page {pages_fetched + 1}")
                    
                    # Check for next page token
                    pagination = results.get("serpapi_pagination", {})
                    next_page_token = pagination.get("next_page_token")
                    
                    if not next_page_token:
                        print("No next page token available. Stopping pagination.")
                        break
                        
                    pages_fetched += 1
                    
                except Exception as e:
                    print(f"Error during SerpAPI search: {str(e)}")
                    break
                    
                    if len(page_jobs) < 10:
                        break
                        
                except Exception as e:
                    print(f"Error fetching page: {str(e)}")
                    break
            
            # Deduplicate by job_id if possible
            unique_jobs = []
            seen_ids = set()
            for job in all_jobs:
                job_id = job.get("job_id", job.get("title", "") + job.get("company_name", ""))
                if job_id not in seen_ids:
                    seen_ids.add(job_id)
                    unique_jobs.append(job)

            print(f"Success! Found {len(unique_jobs)} unique job postings from Google Jobs")
            jobs = unique_jobs
            
            # Log detailed job information
            if jobs:
                print(f"\n{'='*60}")
                print(f"DETAILED JOB RESULTS FROM GOOGLE JOBS:")
                print(f"{'='*60}")
                for idx, job in enumerate(jobs, 1):
                    title = job.get("title", "No title")
                    company = job.get("company_name", "Unknown company")
                    location = job.get("location", "Unknown location")
                    via = job.get("via", "Unknown source")
                    description = job.get("description", "")[:150]
                    
                    print(f"\n[{idx}] {title}")
                    print(f"    Company: {company}")
                    print(f"    Location: {location}")
                    print(f"    Via: {via}")
                    print(f"    Description: {description}...")
                print(f"{'='*60}\n")
            
            print(f"{'='*60}\n")
            
            return jobs
        
        except Exception as e:
            print(f"ERROR: SerpAPI search failed: {str(e)}")
            return []
    
    def _match_jobs_with_llm(self, resume: ParsedResume, search_results: List[Dict[str, Any]]) -> List[JobMatch]:
        """
        Use LLM to analyze search results and match jobs to candidate.
        
        Args:
            resume: Parsed resume data
            search_results: Raw search results from SerpAPI
            
        Returns:
            List of matched jobs
        """
        try:
            print(f"\n{'='*60}")
            print(f"MATCHING JOBS WITH LLM (GPT-4o)")
            print(f"{'='*60}")
            print(f"Processing {len(search_results)} job postings...")
            
            # Prepare job data for LLM
            jobs_summary = []
            # Process up to 50 jobs (since we fetch more now)
            for idx, job in enumerate(search_results[:50], 1):
                # Extract the best apply link
                # Prioritize direct links from apply_options if available
                apply_link = ""
                apply_options = job.get("apply_options", [])
                if apply_options and len(apply_options) > 0:
                    # Take the first option's link (usually the most direct one)
                    apply_link = apply_options[0].get("link", "")
                
                # Fallback to share_link if no direct apply options or link is empty
                if not apply_link:
                    apply_link = job.get("share_link", job.get("link", ""))

                jobs_summary.append({
                    "index": idx,
                    "title": job.get("title", ""),
                    "company": job.get("company_name", ""),
                    "location": job.get("location", ""),
                    # Increase limit to 4000 chars to ensure LLM sees "Requirements" and "Experience" sections
                    "description": job.get("description", "")[:4000], 
                    "via": job.get("via", ""),
                    "apply_link": apply_link,
                    "posted_at": job.get("detected_extensions", {}).get("posted_at", ""),
                })
            
            print(f"Prepared {len(jobs_summary)} jobs for LLM analysis with detailed descriptions")
            print(f"Calling OpenAI API...")
            
            system_prompt = f"""You are an expert job matching AI. Analyze job postings and match them to a candidate's profile.

CRITICAL REQUIREMENTS:
1. **RECENCY**: Prefer recently posted jobs. Reject jobs explicitly marked as old.
2. **Experience Level MUST match** (non-negotiable):
   - **0-2 years**: Match ONLY "Junior"/"Entry-level" roles.
   - **2-5 years**: Match "Mid-level"/"Associate" roles.
   - **5-10 years**: Match "Senior" roles.
   - **10+ years**: Match "Staff", "Principal", "Architect", "Lead", "Head", "Director" roles.
   - **15+ years**: REJECT generic "Senior" roles unless they are leadership/architect level. Match ONLY strategic/high-level roles.
3. **Overqualification Check**:
   - If candidate has 15+ years, DO NOT match jobs requiring 5-8 years. This is a mismatch.
   - Look for "Architect", "Principal", "Staff", "Director" in titles for 15+yr candidates.
4. Return ONLY real jobs with valid apply links.
5. NO internships or irrelevant roles.

Candidate Profile:
- Name: {resume.name}
- Experience: {resume.total_experience_years} years
- Current Role: {resume.current_role}
- Skills: {', '.join(resume.skills)}
- Tools: {', '.join(resume.tools)}
- Domains: {', '.join(resume.domains)}
- Location Preference: {resume.location_preference or 'India/Remote'}

Return top 10-15 highly relevant jobs as a JSON object with a "jobs" array. Each job must have:
- job_title: Exact job title
- company: Company name
- location: Job location
- job_type: "Full-time", "Remote", or "Hybrid"
- job_description: Brief description (2-3 sentences)
- required_skills: List of key required skills
- apply_link: Direct URL to apply
- source: Source (e.g., "via LinkedIn", "via Indeed")
- why_it_matches_my_profile: Specific explanation

Return ONLY valid JSON, no additional text."""

            user_prompt = f"""Here are the job postings from Google Jobs:

{json.dumps(jobs_summary, indent=2)}

Analyze and return the top 10-15 jobs that best match the candidate's profile.
Focus on experience level matching and job relevance.

Return as JSON: {{"jobs": [...]}}"""

            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            print(f"LLM response received!")
            print(f"Tokens used: {response.usage.total_tokens}")
            print(f"Parsing JSON response...")
            
            # Parse the JSON response
            llm_response = json.loads(response.choices[0].message.content)
            jobs_data = llm_response.get("jobs", [])
            
            print(f"LLM returned {len(jobs_data)} job matches")
            print(f"\nValidating jobs...")
            
            # Validate and create JobMatch objects
            matched_jobs = []
            for idx, job_data in enumerate(jobs_data[:self.max_jobs], 1):
                try:
                    job = JobMatch(**job_data)
                    matched_jobs.append(job)
                    print(f"  [{idx}] {job.job_title} at {job.company} ({job.source})")
                except Exception as e:
                    print(f"  [X] Job {idx}: Validation failed - {str(e)}")
                    continue
            
            print(f"\nSuccessfully validated {len(matched_jobs)} jobs")
            print(f"{'='*60}\n")
            
            return matched_jobs
        
        except json.JSONDecodeError as e:
            print(f"ERROR: Failed to parse LLM response as JSON: {str(e)}")
            raise Exception(f"Failed to parse LLM job matching response: {str(e)}")
        except Exception as e:
            print(f"ERROR: LLM matching failed: {str(e)}")
            raise Exception(f"Failed to match jobs with LLM: {str(e)}")
    
    def find_jobs(self, resume: ParsedResume, preferred_roles: List[str] = None) -> List[JobMatch]:
        """
        Find and match jobs for a candidate.
        
        Args:
            resume: Parsed resume data
            preferred_roles: Optional list of user-preferred roles
            
        Returns:
            List of matched jobs
            
        Raises:
            Exception: If job discovery fails
        """
        try:
            print(f"\n{'#'*60}")
            print(f"# STARTING JOB DISCOVERY")
            print(f"# Candidate: {resume.name}")
            print(f"# Experience: {resume.total_experience_years} years ({resume.seniority_level})")
            print(f"# Role: {resume.current_role}")
            if preferred_roles:
                print(f"# Preferred Roles: {preferred_roles}")
            print(f"{'#'*60}\n")
            
            # Build search query
            search_query = self._build_search_query(resume, preferred_roles)
            
            # Extract country from location preference (avoid being too specific)
            # If location is "Vadodara, Gujarat, India" -> use "India"
            # If location is "Remote" -> use "India" as default but mark for remote
            location_pref = resume.location_preference or "India"
            
            # Check for explicit remote keywords
            explicit_remote_terms = ["remote", "work from home", "wfh"]
            is_explicit_remote = any(term in location_pref.lower() for term in explicit_remote_terms)
            
            # User rule: If location is "India", they are OK with Remote/WFH/Office.
            # So is_remote_preferred is True for explicit remote OR India.
            is_remote_preferred = is_explicit_remote or "india" in location_pref.lower()
            
            # Extract country (last part after comma, or the whole string)
            if "," in location_pref:
                # Take the last part (country)
                location = location_pref.split(",")[-1].strip()
            elif is_explicit_remote:
                location = "India"  # Default to India for remote jobs if no country specified
            else:
                location = location_pref
            
            # Only append "Remote" to query if user EXPLICITLY asked for Remote/WFH
            # If they just said "India", we want WFO + Remote, so we don't force "Remote" in query
            if is_explicit_remote:
                search_query += " Remote"
            
            print(f"Location preference from resume: {location_pref}")
            print(f"Using location for search: {location}")
            print(f"Is Remote Preferred: {is_remote_preferred}")
            print(f"Final Query with Remote: {search_query}\n")
            
            # Search for jobs using SerpAPI
            search_results = self._search_jobs_with_serpapi(search_query, location)
            
            if not search_results:
                print(f"ERROR: No job search results found")
                raise Exception("No job search results found. Please try again.")
            
            # Match jobs using LLM
            matched_jobs = self._match_jobs_with_llm(resume, search_results)
            
            if not matched_jobs:
                print(f"ERROR: No matching jobs found after LLM filtering")
                raise Exception("No matching jobs found for your profile.")
            
            print(f"\n{'#'*60}")
            print(f"# JOB DISCOVERY COMPLETED SUCCESSFULLY!")
            print(f"# Total jobs matched: {len(matched_jobs)}")
            print(f"{'#'*60}\n")
            
            return matched_jobs
        
        except Exception as e:
            print(f"\nERROR: Job discovery failed - {str(e)}\n")
            raise Exception(f"Job discovery failed: {str(e)}")


# Global instance
job_discovery_service = JobDiscoveryService()
