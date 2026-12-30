from typing import Dict, List, Any

class ATSAnalyzer:
    """
    Simulates an ATS parser to find common compatibility issues.
    """

    def analyze(self, raw_text: str, file_type: str) -> Dict[str, Any]:
        """
        Analyzes the resume for ATS compatibility.
        """
        findings = []

        # Rule 1: Check for non-standard file types
        if file_type.lower() not in ['pdf', 'docx']:
            findings.append({
                "type": "warning",
                "message": f"File type '{file_type}' may not be compatible with all ATS. PDF or DOCX is recommended."
            })

        # Rule 2: Check for use of headers/footers (often ignored by ATS)
        # This is a simplified check. A real implementation would need to inspect the file structure.
        if "confidential" in raw_text.lower() and len(raw_text) < 500: # crude check for footer text
             findings.append({
                "type": "warning",
                "message": "Information in headers or footers might be missed by an ATS. Ensure critical contact info is in the main body."
            })

        # Rule 3: Check for standard section headings
        standard_headings = ["experience", "education", "skills", "summary", "projects"]
        text_lower = raw_text.lower()
        found_headings = [h for h in standard_headings if h in text_lower]
        if len(found_headings) < 2:
            findings.append({
                "type": "suggestion",
                "message": "Use standard section headings (e.g., 'Experience', 'Education', 'Skills') to ensure the ATS parses your resume correctly."
            })

        return {
            "analyzer": "ATS Compatibility",
            "findings": findings,
            "summary": f"ATS analysis found {len(findings)} potential issues."
        }