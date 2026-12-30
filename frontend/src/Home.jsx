import { useState } from 'react';
import {
  Alert,
  AlertDescription,
  AlertIcon,
  AlertTitle,
  Badge,
  Box,
  Button,
  Container,
  Flex,
  Heading,
  HStack,
  SimpleGrid,
  Text,
  VStack,
  useDisclosure,
  useToast,
} from '@chakra-ui/react';
import {
  fetchAuditById,
  fetchAuditHistory,
  runFullAudit,
  uploadJobDescriptionFile,
  uploadResumeFile,
} from './api';
import AuditDashboard from './components/AuditDashboard';
import DropzoneCard from './components/DropzoneCard';
import HistoryDrawer from './components/HistoryDrawer';
import {
  ArrowRightIcon,
  DocumentIcon,
  HistoryIcon,
  SparklesIcon,
  TargetIcon,
} from './components/Icons';

const SAMPLE_RESUME = `Jordan Taylor
jordan.taylor@example.com | (415) 555-0192 | San Francisco, CA

Summary
Senior Full-Stack Engineer with 6+ years of experience building cloud-native web applications in Python, FastAPI, React, and PostgreSQL. Delivered 40% faster API response times across high-traffic SaaS platforms.

Experience
- Architected FastAPI and PostgreSQL microservices serving 180k daily active users, reducing p95 latency by 42%.
- Led a 4-engineer squad to migrate monolithic frontend into React + TypeScript, boosting release velocity by 2x.
- Automated CI/CD pipelines with Docker and GitHub Actions, cutting deployment errors by 65%.

Skills
Python, FastAPI, React, TypeScript, PostgreSQL, Docker, AWS, Git, REST, CI/CD

Projects
Resume Intelligence Engine — Built an ATS parser and scoring pipeline processing 10k+ PDF/DOCX resumes with 99.2% extraction accuracy.

Education
B.S. in Computer Science, University of California, 2019`;

const SAMPLE_JD = `Senior Backend / Full-Stack Engineer

Requirements:
- 4+ years of production experience with Python, FastAPI, or Django
- Strong proficiency in SQL, PostgreSQL, and Redis
- Experience building modern UIs with React and TypeScript
- Hands-on experience with Docker, Kubernetes, AWS, and CI/CD pipelines
- Familiarity with Agile, scalability, and automated testing`;

export default function Home() {
  const [resumeMode, setResumeMode] = useState('file');
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeText, setResumeText] = useState('');

  const [jdMode, setJdMode] = useState('file');
  const [jdFile, setJdFile] = useState(null);
  const [jdText, setJdText] = useState('');

  const [isLoading, setIsLoading] = useState(false);
  const [loadingStage, setLoadingStage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const [auditResult, setAuditResult] = useState(null);

  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const historyDrawer = useDisclosure();
  const toast = useToast();

  const hasResumeInput =
    (resumeMode === 'file' && Boolean(resumeFile)) ||
    (resumeMode === 'text' && Boolean(resumeText.trim()));

  const handleLoadSample = () => {
    setResumeMode('text');
    setResumeFile(null);
    setResumeText(SAMPLE_RESUME);
    setJdMode('text');
    setJdFile(null);
    setJdText(SAMPLE_JD);
    setErrorMessage('');
  };

  const handleOpenHistory = async () => {
    historyDrawer.onOpen();
    setHistoryLoading(true);
    try {
      const items = await fetchAuditHistory(15);
      setHistory(items);
    } catch (err) {
      toast({
        title: 'Could not load history',
        description: err.response?.data?.detail || err.message,
        status: 'error',
        duration: 4000,
      });
    } finally {
      setHistoryLoading(false);
    }
  };

  const handleSelectHistoryAudit = async (auditId) => {
    historyDrawer.onClose();
    setIsLoading(true);
    setLoadingStage('Loading saved audit report...');
    setErrorMessage('');
    try {
      const report = await fetchAuditById(auditId);
      setAuditResult(report);
    } catch (err) {
      setErrorMessage(
        err.response?.data?.detail || 'Failed to load saved audit report.'
      );
    } finally {
      setIsLoading(false);
      setLoadingStage('');
    }
  };

  const handleSubmit = async () => {
    if (!hasResumeInput) {
      setErrorMessage('Please upload a PDF/DOCX resume or paste your resume text.');
      return;
    }

    setIsLoading(true);
    setErrorMessage('');

    try {
      let resumeId = null;
      let fileType = 'pdf';

      if (resumeMode === 'file' && resumeFile) {
        setLoadingStage('Uploading & extracting resume sections...');
        const uploadedResume = await uploadResumeFile(resumeFile);
        resumeId = uploadedResume.resume_id;
        const ext = resumeFile.name.split('.').pop()?.toLowerCase();
        if (ext) fileType = ext;
      }

      let jdId = null;
      if (jdMode === 'file' && jdFile) {
        setLoadingStage('Parsing target job description...');
        const uploadedJd = await uploadJobDescriptionFile(jdFile);
        jdId = uploadedJd.jd_id;
      }

      setLoadingStage('Running ATS, grammar, scoring & JD match checks...');
      const fullReport = await runFullAudit({
        resume_id: resumeId,
        resume_text: resumeMode === 'text' ? resumeText.trim() : null,
        jd_id: jdId,
        jd_text: jdMode === 'text' && jdText.trim() ? jdText.trim() : null,
        file_type: fileType,
      });

      setAuditResult(fullReport);
      toast({
        title: 'Audit complete',
        description: `Overall score: ${fullReport.overall_score}/100 (${fullReport.score_band})`,
        status: 'success',
        duration: 4000,
        isClosable: true,
      });
    } catch (err) {
      const rawDetail = err.response?.data?.detail;
      let detail = '';
      if (typeof rawDetail === 'string') {
        detail = rawDetail;
      } else if (Array.isArray(rawDetail)) {
        detail = rawDetail.map((d) => d.msg || JSON.stringify(d)).join('; ');
      } else if (err.code === 'ECONNABORTED') {
        detail = 'The audit request timed out. Please try again.';
      } else if (err.response) {
        detail = `Server returned status ${err.response.status}.`;
      } else {
        detail =
          'Could not connect to the audit API. If running locally, start the backend on port 8000; if live, the Render server may be waking up—please retry in a few seconds.';
      }
      setErrorMessage(detail);
    } finally {
      setIsLoading(false);
      setLoadingStage('');
    }
  };

  return (
    <Box minH="100vh" bg="#F8FAFC">
      {/* Top Navigation */}
      <Box
        as="header"
        position="sticky"
        top={0}
        zIndex={20}
        bg="rgba(255, 255, 255, 0.88)"
        backdropFilter="blur(12px)"
        borderBottomWidth="1px"
        borderColor="gray.200"
      >
        <Container maxW="6xl" py={3.5}>
          <Flex justify="space-between" align="center" gap={4}>
            <HStack spacing={3}>
              <Flex
                w={9}
                h={9}
                borderRadius="xl"
                bg="brand.600"
                color="white"
                align="center"
                justify="center"
                boxShadow="0 4px 12px rgba(79, 70, 229, 0.25)"
              >
                <SparklesIcon size={5} />
              </Flex>
              <Box>
                <Text fontWeight="800" fontSize="md" color="gray.900" lineHeight="1.1">
                  Resume Audit Platform
                </Text>
                <Text fontSize="xs" color="gray.500">
                  ATS Compatibility · Scoring Engine · JD Match
                </Text>
              </Box>
            </HStack>

            <HStack spacing={2}>
              {auditResult && (
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => setAuditResult(null)}
                >
                  Upload New
                </Button>
              )}
              <Button
                size="sm"
                variant="outline"
                leftIcon={<HistoryIcon size={4} />}
                onClick={handleOpenHistory}
              >
                History
              </Button>
            </HStack>
          </Flex>
        </Container>
      </Box>

      {/* Main Content */}
      <Container maxW="6xl" py={{ base: 6, md: 10 }}>
        {errorMessage && (
          <Alert
            status="error"
            borderRadius="2xl"
            mb={6}
            borderWidth="1px"
            borderColor="red.200"
          >
            <AlertIcon />
            <Box flex="1">
              <AlertTitle fontSize="sm">Audit could not be completed</AlertTitle>
              <AlertDescription fontSize="sm">{errorMessage}</AlertDescription>
            </Box>
          </Alert>
        )}

        {auditResult ? (
          <AuditDashboard
            result={auditResult}
            onReset={() => {
              setAuditResult(null);
              setErrorMessage('');
            }}
          />
        ) : (
          <VStack align="stretch" spacing={8}>
            {/* Hero Header */}
            <Box textAlign="center" maxW="2xl" mx="auto" pt={{ base: 2, md: 4 }}>
              <Badge
                colorScheme="indigo"
                borderRadius="full"
                px={3}
                py={1}
                mb={3}
                fontSize="xs"
                fontWeight="700"
              >
                8-Category Resume Scoring &amp; ATS Diagnostics
              </Badge>
              <Heading
                as="h1"
                size={{ base: 'xl', md: '2xl' }}
                color="gray.900"
                letterSpacing="-0.03em"
                lineHeight="1.15"
                mb={3}
              >
                Audit your resume before the recruiter sees it
              </Heading>
              <Text fontSize={{ base: 'sm', md: 'md' }} color="gray.600" lineHeight="1.6">
                Upload your PDF or DOCX resume and optionally pair it with a target job
                description to get an instant ATS score, skill gap breakdown, and tailored
                rewrite guidance.
              </Text>
              <HStack justify="center" mt={4} spacing={3}>
                <Button
                  size="sm"
                  variant="outline"
                  colorScheme="indigo"
                  leftIcon={<SparklesIcon size={4} />}
                  onClick={handleLoadSample}
                >
                  Try with Sample Resume &amp; JD
                </Button>
              </HStack>
            </Box>

            {/* Two-Column Intake Cards */}
            <SimpleGrid columns={{ base: 1, lg: 2 }} spacing={6}>
              <DropzoneCard
                title="Your Resume"
                subtitle="PDF or DOCX up to 10 MB, or paste plain text"
                badgeText="Required"
                badgeColor="indigo"
                accept=".pdf,.docx"
                acceptLabel="Supports .PDF and .DOCX"
                file={resumeFile}
                onFileChange={setResumeFile}
                textValue={resumeText}
                onTextChange={setResumeText}
                mode={resumeMode}
                onModeChange={setResumeMode}
                placeholder="Paste your resume text here (include Summary, Experience, Skills, Education)..."
                icon={<DocumentIcon size={5} />}
              />

              <DropzoneCard
                title="Target Job Description"
                subtitle="Compare resume skills & keywords against the role"
                badgeText="Optional"
                badgeColor="teal"
                accept=".pdf,.docx,.txt"
                acceptLabel="Supports .PDF, .DOCX, and .TXT"
                file={jdFile}
                onFileChange={setJdFile}
                textValue={jdText}
                onTextChange={setJdText}
                mode={jdMode}
                onModeChange={setJdMode}
                placeholder="Paste the job description or required qualifications here..."
                icon={<TargetIcon size={5} />}
              />
            </SimpleGrid>

            {/* Submit Bar */}
            <Flex
              bg="white"
              borderWidth="1px"
              borderColor="gray.200"
              borderRadius="2xl"
              p={{ base: 4, md: 5 }}
              align={{ base: 'stretch', sm: 'center' }}
              justify="space-between"
              direction={{ base: 'column', sm: 'row' }}
              gap={4}
              boxShadow="0 2px 10px rgba(15, 23, 42, 0.04)"
            >
              <Box>
                <Text fontWeight="700" fontSize="sm" color="gray.900">
                  {isLoading
                    ? loadingStage || 'Analyzing resume...'
                    : hasResumeInput
                    ? 'Ready to run 8-category audit & diagnostics'
                    : 'Add your resume to begin'}
                </Text>
                <Text fontSize="xs" color="gray.500">
                  Evaluates ATS parseability, experience impact, grammar, skills, and JD keyword alignment.
                </Text>
              </Box>

              <Button
                size="lg"
                colorScheme="indigo"
                bg="brand.600"
                _hover={{ bg: 'brand.700' }}
                px={7}
                rightIcon={<ArrowRightIcon size={4} />}
                onClick={handleSubmit}
                isLoading={isLoading}
                loadingText="Auditing..."
                isDisabled={!hasResumeInput}
                flexShrink={0}
              >
                Run Full Audit
              </Button>
            </Flex>
          </VStack>
        )}
      </Container>

      <HistoryDrawer
        isOpen={historyDrawer.isOpen}
        onClose={historyDrawer.onClose}
        history={history}
        isLoading={historyLoading}
        onSelectAudit={handleSelectHistoryAudit}
      />
    </Box>
  );
}
