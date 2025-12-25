"""
API routes for the job matching application.
Handles resume upload and job discovery endpoints.
"""

import io
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from ..models import UploadResponse, JobSearchRequest, JobSearchResponse, ErrorResponse
from ..services.resume_extractor import resume_extractor
from ..services.resume_parser import resume_parser
from ..services.job_discovery import job_discovery_service
from ..storage.memory_store import memory_store
from ..config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["jobs"])
settings = get_settings()


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "message": "AI Job Matching API is running",
        "active_sessions": memory_store.get_session_count()
    }


@router.post("/upload-resume", response_model=UploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    """
    Upload and parse a resume.
    
    Accepts PDF or DOCX files, extracts text, parses with LLM,
    and returns a session ID with parsed data.
    """
    logger.info(f"\n{'*'*60}")
    logger.info(f"RECEIVED: POST /api/upload-resume")
    logger.info(f"Filename: {file.filename if file.filename else 'No filename'}")
    logger.info(f"{'*'*60}\n")
    
    try:
        # Validate file extension
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        file_ext = file.filename.lower().split('.')[-1]
        if f".{file_ext}" not in settings.allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Only {', '.join(settings.allowed_extensions)} are supported"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Validate file size
        file_size_mb = len(file_content) / (1024 * 1024)
        if file_size_mb > settings.max_file_size_mb:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size is {settings.max_file_size_mb}MB"
            )
        
        # Extract text from resume
        try:
            file_stream = io.BytesIO(file_content)
            resume_text = resume_extractor.extract_text(file_stream, file.filename)
        except Exception as e:
            raise HTTPException(
                status_code=422,
                detail=f"Failed to extract text from resume: {str(e)}"
            )
        
        # Parse resume with LLM
        try:
            parsed_resume = resume_parser.parse_resume(resume_text)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to parse resume: {str(e)}"
            )
        
        # Generate session ID and store
        session_id = memory_store.generate_session_id()
        memory_store.store_resume(session_id, parsed_resume)
        
        return UploadResponse(
            session_id=session_id,
            message="Resume uploaded and parsed successfully",
            parsed_resume=parsed_resume
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error during resume upload: {str(e)}"
        )


@router.post("/find-jobs", response_model=JobSearchResponse)
async def find_jobs(request: JobSearchRequest):
    """
    Find matching jobs for a candidate.
    
    Uses the session ID to retrieve parsed resume data,
    then discovers and matches relevant job opportunities.
    """
    logger.info(f"\n{'*'*60}")
    logger.info(f"RECEIVED: POST /api/find-jobs")
    logger.info(f"Session ID: {request.session_id}")
    logger.info(f"{'*'*60}\n")
    
    try:
        # Retrieve parsed resume from storage
        # Use get_resume which returns the ParsedResume object directly
        resume = memory_store.get_resume(request.session_id)
        if not resume:
            logger.error(f"Session not found: {request.session_id}")
            raise HTTPException(status_code=404, detail="Session not found or expired")
        
        # Discover jobs with user preferred roles (if provided)
        matched_jobs = job_discovery_service.find_jobs(resume, request.preferred_roles)
        
        logger.info(f"Found {len(matched_jobs)} matching jobs")
        
        return JobSearchResponse(
            jobs=matched_jobs,
            total_count=len(matched_jobs),
            message=f"Found {len(matched_jobs)} matching jobs"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error during job search: {str(e)}"
        )
