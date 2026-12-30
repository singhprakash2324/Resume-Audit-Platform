from fastapi import APIRouter
from . import resumes, job_descriptions

api_router = APIRouter()

api_router.include_router(resumes.router, prefix="/resumes", tags=["Resumes"])
api_router.include_router(job_descriptions.router, prefix="/job-descriptions", tags=["Job Descriptions"])
