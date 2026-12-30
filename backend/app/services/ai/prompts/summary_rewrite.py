def get_summary_rewrite_prompt(summary_text: str) -> str:
    return f"""
    The following is a professional summary from a resume. Please rewrite it to be more impactful and concise.
    Focus on highlighting key skills and achievements.

    Original Summary:
    {summary_text}

    Rewritten Summary:
    """