def get_experience_rewrite_prompt(experience_text: str) -> str:
    return f"""
    The following is a description of a job experience from a resume.
    Please rewrite the bullet points to start with strong action verbs and include quantifiable results where possible.
    Make it sound more professional and achievement-oriented.

    Original Experience:
    {experience_text}

    Rewritten Experience:
    """