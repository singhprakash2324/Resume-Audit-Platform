def get_skills_rewrite_prompt(skills_text: str) -> str:
    return f"""
    The following is a list of skills from a resume.
    Please organize them into logical categories (e.g., "Programming Languages", "Tools", "Soft Skills").
    Also, suggest any related skills that might be missing based on the provided list.

    Original Skills:
    {skills_text}

    Organized and Enhanced Skills:
    """