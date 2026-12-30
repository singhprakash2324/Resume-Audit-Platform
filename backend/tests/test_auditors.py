import unittest
from app.services.auditors.section_auditor import SectionAuditor
from app.services.auditors.ats_analyzer import ATSAnalyzer
from app.services.auditors.grammar_auditor import GrammarAuditor

class TestAuditors(unittest.TestCase):

    def setUp(self):
        self.section_auditor = SectionAuditor()
        self.ats_analyzer = ATSAnalyzer()
        self.grammar_auditor = GrammarAuditor()

    def test_experience_audit(self):
        text = "I was responsible for tasks."
        result = self.section_auditor.audit_experience_section(text)
        self.assertGreater(len(result["findings"]), 0)
        self.assertIn("action verbs", result["findings"][0]["message"])

        text_good = "Developed a new system that increased efficiency by 20%."
        result_good = self.section_auditor.audit_experience_section(text_good)
        self.assertEqual(len(result_good["findings"]), 0)

    def test_ats_analyzer(self):
        text = "My awesome resume"
        result = self.ats_analyzer.analyze(text, "jpeg")
        self.assertEqual(len(result["findings"]), 2) # file type and headings
        self.assertIn("jpeg", result["findings"][0]["message"])

    def test_grammar_audit(self):
        # This is a basic test. The language tool might not be available in all test environments.
        if self.grammar_auditor.tool:
            text = "this is a testt of the spell checker."
            result = self.grammar_auditor.audit(text)
            self.assertGreater(len(result["findings"]), 0)
            self.assertIn("testt", result["findings"][0]["context"])

if __name__ == '__main__':
    unittest.main()