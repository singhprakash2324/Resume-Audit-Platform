from fastapi import APIRouter, Depends
from typing import Set

from ..schemas.job_match import JobMatchRequest, JobMatchResponse
from ..services.jd_match.requirement_parser import RequirementParser
from ..services.jd_match.matcher import JdMatcher

router = APIRouter()


def get_resume_skills(resume_text: str) -> Set[str]:
    """
    Extracts technical skills from resume text using the shared skill taxonomy.
    """
    return RequirementParser.extract_skills(resume_text)


@router.post("/match/job-description", response_model=JobMatchResponse, tags=["Job Matching"])
def match_job_description(
    request: JobMatchRequest,
    parser: RequirementParser = Depends(RequirementParser),
    matcher: JdMatcher = Depends(JdMatcher),
):
    """
    Analyzes a resume against a job description and provides a match score.
    """
    jd_requirements = parser.parse(request.job_description_text)
    resume_skills = get_resume_skills(request.resume_text)
    return matcher.match(resume_skills, jd_requirements)
