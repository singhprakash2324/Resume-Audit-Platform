import { Box, Flex, Text, Badge } from '@chakra-ui/react';

function getScorePalette(score) {
  if (score >= 85) {
    return {
      stroke: '#059669',
      track: '#D1FAE5',
      badgeScheme: 'green',
      textColor: 'emerald.700',
    };
  }
  if (score >= 70) {
    return {
      stroke: '#4F46E5',
      track: '#E0E7FF',
      badgeScheme: 'indigo',
      textColor: 'indigo.700',
    };
  }
  if (score >= 55) {
    return {
      stroke: '#D97706',
      track: '#FEF3C7',
      badgeScheme: 'orange',
      textColor: 'orange.700',
    };
  }
  return {
    stroke: '#E11D48',
    track: '#FFE4E6',
    badgeScheme: 'red',
    textColor: 'red.700',
  };
}

export default function ScoreRing({ score, band, size = 148 }) {
  const strokeWidth = 11;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const clamped = Math.max(0, Math.min(100, score));
  const offset = circumference - (clamped / 100) * circumference;
  const palette = getScorePalette(clamped);

  return (
    <Flex direction="column" align="center" gap={3}>
      <Box position="relative" w={`${size}px`} h={`${size}px`}>
        <svg
          width={size}
          height={size}
          viewBox={`0 0 ${size} ${size}`}
          role="img"
          aria-label={`Overall resume score ${clamped} out of 100`}
        >
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={palette.track}
            strokeWidth={strokeWidth}
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={palette.stroke}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            transform={`rotate(-90 ${size / 2} ${size / 2})`}
            style={{ transition: 'stroke-dashoffset 0.7s cubic-bezier(0.22, 1, 0.36, 1)' }}
          />
        </svg>
        <Flex
          position="absolute"
          inset={0}
          direction="column"
          align="center"
          justify="center"
        >
          <Text
            fontSize="3xl"
            fontWeight="800"
            lineHeight="1"
            fontFamily="mono"
            color="gray.900"
          >
            {clamped}
          </Text>
          <Text fontSize="xs" fontWeight="600" color="gray.500" mt={1}>
            / 100
          </Text>
        </Flex>
      </Box>
      <Badge
        px={3}
        py={1}
        borderRadius="full"
        colorScheme={palette.badgeScheme}
        fontSize="xs"
        fontWeight="700"
        letterSpacing="0.02em"
      >
        {band}
      </Badge>
    </Flex>
  );
}
