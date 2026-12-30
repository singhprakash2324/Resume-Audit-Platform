import re
from typing import Dict, List, Tuple

class SectionDetector:
    # More robust regex might be needed for real-world resumes
    SECTION_KEYWORDS = {
        "professional_summary": [r"summary", r"objective", r"profile"],
        "work_experience": [r"experience", r"employment history", r"work history"],
        "skills": [r"skills", r"technical skills", r"competencies"],
        "education_certifications": [r"education", r"certifications", r"training"],
        "projects": [r"projects", r"personal projects"],
        "contact_information": [r"contact"] # Less likely to be a header
    }

    @classmethod
    def parse_sections(cls, raw_text: str) -> Tuple[Dict[str, str], List[str]]:
        """
        A simple rule-based approach to detect and parse resume sections.
        Returns a dictionary of detected sections and a list of missing sections.
        """
        sections = {}
        section_boundaries = []
        
        lines = raw_text.split('\n')
        
        # Find potential section headers
        for i, line in enumerate(lines):
            for section_key, keywords in cls.SECTION_KEYWORDS.items():
                for keyword in keywords:
                    if re.search(r'^\s*' + keyword + r'\s*$', line, re.IGNORECASE):
                        section_boundaries.append((section_key, i))
                        break
        
        # Sort boundaries by line number
        section_boundaries.sort(key=lambda x: x[1])
        
        if not section_boundaries:
            # If no headers found, assume the whole text is one block
            # A more sophisticated parser would be needed here
            sections["full_resume_text"] = raw_text
            missing = list(cls.SECTION_KEYWORDS.keys())
            return sections, missing

        # Extract content between boundaries
        for i, (section_key, start_line) in enumerate(section_boundaries):
            end_line = len(lines)
            if i + 1 < len(section_boundaries):
                end_line = section_boundaries[i+1][1]
            
            content_lines = lines[start_line+1:end_line]
            sections[section_key] = "\n".join(content_lines).strip()

        # A simple contact info detector (often at the top)
        if "contact_information" not in sections:
            # Heuristic: look for email/phone in the first few lines
            top_block = "\n".join(lines[:section_boundaries[0][1]] if section_boundaries else lines[:10])
            if re.search(r'[\w\.-]+@[\w\.-]+', top_block) or re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', top_block):
                 sections["contact_information"] = top_block.strip()

        detected_keys = set(sections.keys())
        all_keys = set(cls.SECTION_KEYWORDS.keys())
        missing_sections = list(all_keys - detected_keys)
        
        return sections, missing_sections