import {
  Badge,
  Box,
  Button,
  Divider,
  Flex,
  Grid,
  GridItem,
  Heading,
  HStack,
  Progress,
  SimpleGrid,
  Tab,
  TabList,
  TabPanel,
  TabPanels,
  Tabs,
  Tag,
  Text,
  VStack,
  Wrap,
  WrapItem,
  useToast,
} from '@chakra-ui/react';
import ScoreRing from './ScoreRing';
import {
  AlertTriangleIcon,
  CheckCircleIcon,
  CopyIcon,
  DocumentIcon,
  DownloadIcon,
  RefreshIcon,
  SparklesIcon,
  TargetIcon,
} from './Icons';

const CATEGORY_LABELS = {
  ats_compatibility: 'ATS Compatibility',
  work_experience: 'Work Experience',
  skills_relevance: 'Skills Relevance',
  professional_summary: 'Professional Summary',
  keywords_optimization: 'JD Keyword Alignment',
  formatting_readability: 'Formatting & Readability',
  education_certifications: 'Education & Certifications',
  projects_achievements: 'Projects & Achievements',
};

const SECTION_LABELS = {
  contact_information: 'Contact Information',
  professional_summary: 'Professional Summary',
  work_experience: 'Work Experience',
  skills: 'Skills',
  education_certifications: 'Education & Certifications',
  projects: 'Projects',
  full_resume_text: 'Unstructured Body',
};

function getScoreBarColor(score) {
  if (score >= 85) return 'green';
  if (score >= 70) return 'indigo';
  if (score >= 55) return 'orange';
  return 'red';
}

function FindingList({ title, subtitle, findings, emptyMessage }) {
  return (
    <Box
      bg="white"
      borderWidth="1px"
      borderColor="gray.200"
      borderRadius="2xl"
      p={5}
    >
      <Flex justify="space-between" align="center" mb={3} gap={2}>
        <Box>
          <Text fontWeight="700" fontSize="md" color="gray.900">
            {title}
          </Text>
          {subtitle && (
            <Text fontSize="xs" color="gray.500" mt={0.5}>
              {subtitle}
            </Text>
          )}
        </Box>
        <Badge
          colorScheme={findings.length === 0 ? 'green' : 'orange'}
          borderRadius="full"
          px={2.5}
          py={0.5}
        >
          {findings.length === 0 ? 'Passed' : `${findings.length} flagged`}
        </Badge>
      </Flex>

      {findings.length === 0 ? (
        <HStack
          p={3.5}
          borderRadius="xl"
          bg="green.50"
          color="green.800"
          spacing={2.5}
        >
          <CheckCircleIcon size={4} />
          <Text fontSize="sm" fontWeight="500">
            {emptyMessage}
          </Text>
        </HStack>
      ) : (
        <VStack align="stretch" spacing={2.5}>
          {findings.map((item, idx) => (
            <Box
              key={idx}
              p={3.5}
              borderRadius="xl"
              bg={item.type === 'warning' ? 'red.50' : 'orange.50'}
              borderWidth="1px"
              borderColor={item.type === 'warning' ? 'red.100' : 'orange.100'}
            >
              <HStack align="flex-start" spacing={2.5}>
                <Box
                  color={item.type === 'warning' ? 'red.600' : 'orange.600'}
                  mt={0.5}
                >
                  <AlertTriangleIcon size={4} />
                </Box>
                <Box flex="1">
                  <Text fontSize="sm" fontWeight="600" color="gray.900">
                    {item.message}
                  </Text>
                  {item.context && (
                    <Text
                      fontSize="xs"
                      fontFamily="mono"
                      color="gray.600"
                      bg="whiteAlpha.800"
                      px={2}
                      py={1}
                      borderRadius="md"
                      mt={1.5}
                    >
                      “...{item.context.trim()}...”
                    </Text>
                  )}
                  {item.replacements?.length > 0 && (
                    <HStack mt={2} spacing={1.5} wrap="wrap">
                      <Text fontSize="xs" color="gray.500">
                        Suggested:
                      </Text>
                      {item.replacements.slice(0, 4).map((rep, rIdx) => (
                        <Tag key={rIdx} size="sm" colorScheme="indigo">
                          {rep}
                        </Tag>
                      ))}
                    </HStack>
                  )}
                </Box>
              </HStack>
            </Box>
          ))}
        </VStack>
      )}
    </Box>
  );
}

export default function AuditDashboard({ result, onReset }) {
  const toast = useToast();

  const categoryEntries = Object.entries(result.category_scores || {});
  const detectedSections = Object.keys(result.parsed_sections || {}).filter(
    (k) => k !== 'full_resume_text'
  );
  const missingSections = result.missing_sections || [];

  const atsFindings = result.ats_analysis?.findings || [];
  const grammarFindings = result.grammar_audit?.findings || [];
  const expFindings = result.section_audits?.experience?.findings || [];
  const eduFindings = result.section_audits?.education?.findings || [];
  const totalFindings =
    atsFindings.length +
    grammarFindings.length +
    expFindings.length +
    eduFindings.length;

  const handleCopy = async (label, text) => {
    try {
      await navigator.clipboard.writeText(text);
      toast({
        title: `${label} recommendation copied`,
        status: 'success',
        duration: 2000,
        isClosable: true,
      });
    } catch {
      toast({
        title: 'Copy failed',
        status: 'error',
        duration: 2000,
      });
    }
  };

  const handleExportJson = () => {
    const blob = new Blob([JSON.stringify(result, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `resume-audit-${result.audit_id.slice(0, 8)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <VStack align="stretch" spacing={6}>
      {/* Executive Summary Banner */}
      <Box
        bg="white"
        borderWidth="1px"
        borderColor="gray.200"
        borderRadius="2xl"
        p={{ base: 5, md: 7 }}
        boxShadow="0 4px 20px rgba(15, 23, 42, 0.05)"
      >
        <Grid
          templateColumns={{ base: '1fr', md: '200px 1fr' }}
          gap={{ base: 6, md: 8 }}
          alignItems="center"
        >
          <GridItem display="flex" justifyContent="center">
            <ScoreRing score={result.overall_score} band={result.score_band} />
          </GridItem>

          <GridItem>
            <Flex
              justify="space-between"
              align={{ base: 'flex-start', sm: 'center' }}
              direction={{ base: 'column', sm: 'row' }}
              gap={3}
              mb={4}
            >
              <Box>
                <HStack spacing={2} mb={1}>
                  <Badge colorScheme="indigo" borderRadius="full" px={2.5}>
                    Audit Complete
                  </Badge>
                  <Text fontSize="xs" fontFamily="mono" color="gray.500">
                    ID {result.audit_id.slice(0, 8)}
                  </Text>
                </HStack>
                <Heading size="lg" color="gray.900" letterSpacing="-0.02em">
                  {result.file_name || 'Resume Audit Report'}
                </Heading>
              </Box>

              <HStack spacing={2}>
                <Button
                  size="sm"
                  variant="outline"
                  leftIcon={<DownloadIcon size={4} />}
                  onClick={handleExportJson}
                >
                  Export JSON
                </Button>
                <Button
                  size="sm"
                  colorScheme="indigo"
                  leftIcon={<RefreshIcon size={4} />}
                  onClick={onReset}
                >
                  New Audit
                </Button>
              </HStack>
            </Flex>

            <SimpleGrid columns={{ base: 2, sm: 4 }} spacing={3} mb={4}>
              <Box p={3} bg="gray.50" borderRadius="xl" borderWidth="1px" borderColor="gray.100">
                <Text fontSize="xs" color="gray.500" fontWeight="600">
                  ATS Score
                </Text>
                <Text fontSize="xl" fontWeight="800" fontFamily="mono" color="gray.900">
                  {result.category_scores?.ats_compatibility?.score ?? 0}%
                </Text>
              </Box>
              <Box p={3} bg="gray.50" borderRadius="xl" borderWidth="1px" borderColor="gray.100">
                <Text fontSize="xs" color="gray.500" fontWeight="600">
                  Sections Found
                </Text>
                <Text fontSize="xl" fontWeight="800" fontFamily="mono" color="gray.900">
                  {detectedSections.length}/6
                </Text>
              </Box>
              <Box p={3} bg="gray.50" borderRadius="xl" borderWidth="1px" borderColor="gray.100">
                <Text fontSize="xs" color="gray.500" fontWeight="600">
                  JD Skill Match
                </Text>
                <Text fontSize="xl" fontWeight="800" fontFamily="mono" color="gray.900">
                  {result.job_match ? `${result.job_match.match_score}%` : '—'}
                </Text>
              </Box>
              <Box p={3} bg="gray.50" borderRadius="xl" borderWidth="1px" borderColor="gray.100">
                <Text fontSize="xs" color="gray.500" fontWeight="600">
                  Action Items
                </Text>
                <Text fontSize="xl" fontWeight="800" fontFamily="mono" color="gray.900">
                  {totalFindings}
                </Text>
              </Box>
            </SimpleGrid>

            <Flex gap={2} wrap="wrap" align="center">
              <Text fontSize="xs" fontWeight="700" color="gray.600" mr={1}>
                Detected:
              </Text>
              {detectedSections.length > 0 ? (
                detectedSections.map((sec) => (
                  <Tag key={sec} size="sm" colorScheme="green" borderRadius="full">
                    {SECTION_LABELS[sec] || sec}
                  </Tag>
                ))
              ) : (
                <Tag size="sm" colorScheme="orange" borderRadius="full">
                  No standard headers parsed
                </Tag>
              )}
              {missingSections.length > 0 && (
                <>
                  <Text fontSize="xs" fontWeight="700" color="gray.600" ml={2} mr={1}>
                    Missing:
                  </Text>
                  {missingSections.map((sec) => (
                    <Tag key={sec} size="sm" colorScheme="red" variant="subtle" borderRadius="full">
                      {SECTION_LABELS[sec] || sec}
                    </Tag>
                  ))}
                </>
              )}
            </Flex>
          </GridItem>
        </Grid>
      </Box>

      {/* Detailed Tabs */}
      <Tabs colorScheme="indigo" variant="soft-rounded" isLazy>
        <TabList
          bg="white"
          p={1.5}
          borderRadius="2xl"
          borderWidth="1px"
          borderColor="gray.200"
          overflowX="auto"
          gap={1}
        >
          <Tab fontSize="sm" fontWeight="600" borderRadius="xl" whiteSpace="nowrap">
            Score Breakdown ({categoryEntries.length})
          </Tab>
          <Tab fontSize="sm" fontWeight="600" borderRadius="xl" whiteSpace="nowrap">
            JD Match {result.job_match ? `(${result.job_match.match_score}%)` : ''}
          </Tab>
          <Tab fontSize="sm" fontWeight="600" borderRadius="xl" whiteSpace="nowrap">
            Diagnostics ({totalFindings})
          </Tab>
          <Tab fontSize="sm" fontWeight="600" borderRadius="xl" whiteSpace="nowrap">
            Recommendations
          </Tab>
          <Tab fontSize="sm" fontWeight="600" borderRadius="xl" whiteSpace="nowrap">
            Parsed Sections
          </Tab>
        </TabList>

        <TabPanels mt={4}>
          {/* Tab 1: Score Breakdown */}
          <TabPanel px={0}>
            <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
              {categoryEntries.map(([key, cat]) => (
                <Box
                  key={key}
                  bg="white"
                  borderWidth="1px"
                  borderColor="gray.200"
                  borderRadius="2xl"
                  p={5}
                >
                  <Flex justify="space-between" align="center" mb={2}>
                    <Box>
                      <Text fontWeight="700" fontSize="md" color="gray.900">
                        {CATEGORY_LABELS[key] || key}
                      </Text>
                      <Text fontSize="xs" color="gray.500">
                        Weight: {Math.round((cat.weight || 0) * 100)}%
                      </Text>
                    </Box>
                    <Text
                      fontSize="xl"
                      fontWeight="800"
                      fontFamily="mono"
                      color={`${getScoreBarColor(cat.score)}.600`}
                    >
                      {cat.score}/100
                    </Text>
                  </Flex>

                  <Progress
                    value={cat.score}
                    colorScheme={getScoreBarColor(cat.score)}
                    size="sm"
                    borderRadius="full"
                    mb={3}
                  />

                  <Text fontSize="xs" color="gray.600" mb={3}>
                    {cat.explanation}
                  </Text>

                  <Divider mb={3} />

                  <VStack align="stretch" spacing={2}>
                    {(cat.sub_checks || []).map((check, i) => (
                      <HStack key={i} align="flex-start" spacing={2.5}>
                        <Box
                          color={check.passed ? 'green.500' : 'orange.500'}
                          mt={0.5}
                        >
                          {check.passed ? (
                            <CheckCircleIcon size={4} />
                          ) : (
                            <AlertTriangleIcon size={4} />
                          )}
                        </Box>
                        <Box>
                          <Text fontSize="xs" fontWeight="700" color="gray.800">
                            {check.name}
                          </Text>
                          <Text fontSize="xs" color="gray.500">
                            {check.detail}
                          </Text>
                        </Box>
                      </HStack>
                    ))}
                  </VStack>
                </Box>
              ))}
            </SimpleGrid>
          </TabPanel>

          {/* Tab 2: JD Skill Match */}
          <TabPanel px={0}>
            {result.job_match ? (
              <Box
                bg="white"
                borderWidth="1px"
                borderColor="gray.200"
                borderRadius="2xl"
                p={6}
              >
                <Flex
                  justify="space-between"
                  align={{ base: 'flex-start', sm: 'center' }}
                  direction={{ base: 'column', sm: 'row' }}
                  gap={4}
                  mb={5}
                >
                  <HStack spacing={3}>
                    <Flex
                      w={11}
                      h={11}
                      borderRadius="xl"
                      bg="teal.50"
                      color="teal.600"
                      align="center"
                      justify="center"
                    >
                      <TargetIcon size={5} />
                    </Flex>
                    <Box>
                      <Heading size="md" color="gray.900">
                        Job Description Alignment
                      </Heading>
                      <Text fontSize="sm" color="gray.600">
                        {result.job_match.summary}
                      </Text>
                    </Box>
                  </HStack>
                  <Badge
                    colorScheme={getScoreBarColor(result.job_match.match_score)}
                    fontSize="lg"
                    fontFamily="mono"
                    px={4}
                    py={1.5}
                    borderRadius="xl"
                  >
                    {result.job_match.match_score}% Match
                  </Badge>
                </Flex>

                <Progress
                  value={result.job_match.match_score}
                  colorScheme={getScoreBarColor(result.job_match.match_score)}
                  size="md"
                  borderRadius="full"
                  mb={6}
                />

                <SimpleGrid columns={{ base: 1, md: 2 }} spacing={6}>
                  <Box p={4} bg="green.50" borderRadius="xl" borderWidth="1px" borderColor="green.100">
                    <Text fontWeight="700" fontSize="sm" color="green.900" mb={3}>
                      Matched Skills ({result.job_match.matched_skills?.length || 0})
                    </Text>
                    {result.job_match.matched_skills?.length > 0 ? (
                      <Wrap spacing={2}>
                        {result.job_match.matched_skills.map((skill) => (
                          <WrapItem key={skill}>
                            <Tag colorScheme="green" borderRadius="full" px={3} py={1}>
                              {skill}
                            </Tag>
                          </WrapItem>
                        ))}
                      </Wrap>
                    ) : (
                      <Text fontSize="xs" color="green.800">
                        No direct skill matches detected yet.
                      </Text>
                    )}
                  </Box>

                  <Box p={4} bg="red.50" borderRadius="xl" borderWidth="1px" borderColor="red.100">
                    <Text fontWeight="700" fontSize="sm" color="red.900" mb={3}>
                      Missing / Unmatched Skills ({result.job_match.missing_skills?.length || 0})
                    </Text>
                    {result.job_match.missing_skills?.length > 0 ? (
                      <Wrap spacing={2}>
                        {result.job_match.missing_skills.map((skill) => (
                          <WrapItem key={skill}>
                            <Tag colorScheme="red" borderRadius="full" px={3} py={1}>
                              {skill}
                            </Tag>
                          </WrapItem>
                        ))}
                      </Wrap>
                    ) : (
                      <Text fontSize="xs" color="red.800">
                        All extracted job description skills are covered!
                      </Text>
                    )}
                  </Box>
                </SimpleGrid>
              </Box>
            ) : (
              <Box
                bg="white"
                borderWidth="1px"
                borderColor="gray.200"
                borderRadius="2xl"
                p={8}
                textAlign="center"
              >
                <Flex
                  w={12}
                  h={12}
                  borderRadius="full"
                  bg="gray.100"
                  color="gray.500"
                  align="center"
                  justify="center"
                  mx="auto"
                  mb={3}
                >
                  <TargetIcon size={6} />
                </Flex>
                <Heading size="sm" color="gray.900" mb={1}>
                  No Job Description Included
                </Heading>
                <Text fontSize="sm" color="gray.500" maxW="md" mx="auto" mb={4}>
                  Start a new audit and upload or paste a target job description to unlock
                  matched vs. missing keyword analysis.
                </Text>
                <Button size="sm" colorScheme="indigo" onClick={onReset}>
                  Add a Job Description
                </Button>
              </Box>
            )}
          </TabPanel>

          {/* Tab 3: Diagnostics */}
          <TabPanel px={0}>
            <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
              <FindingList
                title="ATS Compatibility Checks"
                subtitle={result.ats_analysis?.summary}
                findings={atsFindings}
                emptyMessage="No ATS formatting or structural red flags detected."
              />
              <FindingList
                title="Grammar & Writing Quality"
                subtitle={result.grammar_audit?.summary}
                findings={grammarFindings}
                emptyMessage="No grammar, spelling, or weak phrasing issues detected."
              />
              <FindingList
                title="Work Experience Section Audit"
                subtitle={result.section_audits?.experience?.summary}
                findings={expFindings}
                emptyMessage="Experience bullets use strong action verbs and measurable metrics."
              />
              <FindingList
                title="Education Section Audit"
                subtitle={result.section_audits?.education?.summary}
                findings={eduFindings}
                emptyMessage="Education section includes institution, degree, and graduation year."
              />
            </SimpleGrid>
          </TabPanel>

          {/* Tab 4: Recommendations */}
          <TabPanel px={0}>
            <SimpleGrid columns={{ base: 1, md: 3 }} spacing={4}>
              {[
                {
                  key: 'summary',
                  title: 'Professional Summary',
                  accent: 'indigo',
                },
                {
                  key: 'experience',
                  title: 'Work Experience',
                  accent: 'teal',
                },
                {
                  key: 'skills',
                  title: 'Skills Architecture',
                  accent: 'purple',
                },
              ].map(({ key, title, accent }) => {
                const text = result.recommendations?.[key] || '';
                return (
                  <Box
                    key={key}
                    bg="white"
                    borderWidth="1px"
                    borderColor="gray.200"
                    borderRadius="2xl"
                    p={5}
                    display="flex"
                    flexDirection="column"
                    justifyContent="space-between"
                    gap={4}
                  >
                    <Box>
                      <HStack justify="space-between" mb={3}>
                        <HStack spacing={2}>
                          <Flex
                            w={8}
                            h={8}
                            borderRadius="lg"
                            bg={`${accent}.50`}
                            color={`${accent}.600`}
                            align="center"
                            justify="center"
                          >
                            <SparklesIcon size={4} />
                          </Flex>
                          <Text fontWeight="700" fontSize="md" color="gray.900">
                            {title}
                          </Text>
                        </HStack>
                      </HStack>
                      <Text fontSize="sm" color="gray.700" lineHeight="1.65" whiteSpace="pre-wrap">
                        {text}
                      </Text>
                    </Box>

                    <Button
                      size="xs"
                      variant="outline"
                      leftIcon={<CopyIcon size={3.5} />}
                      onClick={() => handleCopy(title, text)}
                      alignSelf="flex-start"
                    >
                      Copy Advice
                    </Button>
                  </Box>
                );
              })}
            </SimpleGrid>
          </TabPanel>

          {/* Tab 5: Parsed Sections */}
          <TabPanel px={0}>
            <VStack align="stretch" spacing={4}>
              <SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
                {Object.entries(result.parsed_sections || {}).map(([key, value]) => (
                  <Box
                    key={key}
                    bg="white"
                    borderWidth="1px"
                    borderColor="gray.200"
                    borderRadius="2xl"
                    p={5}
                  >
                    <HStack spacing={2} mb={2}>
                      <DocumentIcon size={4} color="indigo.500" />
                      <Text fontWeight="700" fontSize="sm" color="gray.900">
                        {SECTION_LABELS[key] || key}
                      </Text>
                    </HStack>
                    <Text
                      fontSize="xs"
                      fontFamily="mono"
                      color="gray.700"
                      whiteSpace="pre-wrap"
                      bg="gray.50"
                      p={3}
                      borderRadius="xl"
                      maxH="220px"
                      overflowY="auto"
                    >
                      {value || '(Empty section)'}
                    </Text>
                  </Box>
                ))}
              </SimpleGrid>
            </VStack>
          </TabPanel>
        </TabPanels>
      </Tabs>
    </VStack>
  );
}
