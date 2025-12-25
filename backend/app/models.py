"""
Pydantic models for data validation and serialization.
Defines the data contracts for the API.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class SeniorityLevel(str, Enum):
    """Candidate seniority level."""
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"


class JobType(str, Enum):
    """Job type classification."""
    FULL_TIME = "Full-time"
    REMOTE = "Remote"
    HYBRID = "Hybrid"
    CONTRACT = "Contract"


class ParsedResume(BaseModel):
    """Structured resume data extracted by LLM."""
    name: str = Field(..., description="Candidate's full name")
    total_experience_years: float = Field(..., description="Total years of professional experience")
    current_role: str = Field(..., description="Current or most recent job title")
    skills: List[str] = Field(default_factory=list, description="Technical and soft skills")
    tools: List[str] = Field(default_factory=list, description="Tools and technologies")
    domains: List[str] = Field(default_factory=list, description="Industry domains and areas of expertise")
    education: List[str] = Field(default_factory=list, description="Educational qualifications")
    location_preference: str = Field(default="", description="Preferred work location")
    seniority_level: SeniorityLevel = Field(..., description="Career seniority level")


class JobMatch(BaseModel):
    """Job posting matched to candidate profile."""
    job_title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    location: str = Field(..., description="Job location")
    job_type: str = Field(..., description="Employment type (Full-time, Remote, Hybrid)")
    job_description: str = Field(..., description="Job description and requirements")
    required_skills: List[str] = Field(default_factory=list, description="Required skills for the role")
    apply_link: str = Field(..., description="URL to apply for the job")
    source: str = Field(..., description="Source of the job posting (LinkedIn, Wellfound, etc.)")
    why_it_matches_my_profile: str = Field(..., description="Explanation of why this job matches the candidate")


class UploadResponse(BaseModel):
    """Response after successful resume upload."""
    session_id: str = Field(..., description="Unique session identifier")
    message: str = Field(..., description="Success message")
    parsed_resume: ParsedResume = Field(..., description="Parsed resume data")


class JobSearchRequest(BaseModel):
    """Request to find jobs for a session."""
    session_id: str = Field(..., description="Session ID from resume upload")
    preferred_roles: Optional[List[str]] = Field(None, description="User preferred job roles")


class JobSearchResponse(BaseModel):
    """Response containing matched jobs."""
    jobs: List[JobMatch] = Field(..., description="List of matched job opportunities")
    total_count: int = Field(..., description="Total number of jobs found")
    message: str = Field(..., description="Status message")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
