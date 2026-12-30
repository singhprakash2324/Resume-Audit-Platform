import { useRef, useState } from 'react';
import {
  Box,
  Button,
  Flex,
  HStack,
  IconButton,
  Text,
  Textarea,
  VStack,
  Badge,
} from '@chakra-ui/react';
import { DocumentIcon, UploadCloudIcon, XCircleIcon } from './Icons';

function formatBytes(bytes) {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export default function DropzoneCard({
  title,
  subtitle,
  badgeText,
  badgeColor = 'indigo',
  accept,
  acceptLabel,
  file,
  onFileChange,
  textValue,
  onTextChange,
  mode,
  onModeChange,
  placeholder,
  onLoadSample,
  sampleLabel = 'Load Sample',
  icon,
}) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const dropped = e.dataTransfer?.files?.[0];
    if (dropped) {
      onFileChange(dropped);
      onModeChange('file');
    }
  };

  return (
    <Box
      bg="white"
      borderWidth="1px"
      borderColor="gray.200"
      borderRadius="2xl"
      p={{ base: 5, md: 6 }}
      boxShadow="0 1px 3px rgba(15, 23, 42, 0.05)"
      display="flex"
      flexDirection="column"
      gap={4}
    >
      <Flex justify="space-between" align="flex-start" gap={3} wrap="wrap">
        <HStack spacing={3} align="flex-start">
          <Flex
            w={10}
            h={10}
            borderRadius="xl"
            bg={`${badgeColor}.50`}
            color={`${badgeColor}.600`}
            align="center"
            justify="center"
            flexShrink={0}
          >
            {icon || <DocumentIcon size={5} />}
          </Flex>
          <Box>
            <HStack spacing={2}>
              <Text fontWeight="700" fontSize="md" color="gray.900">
                {title}
              </Text>
              {badgeText && (
                <Badge
                  colorScheme={badgeColor}
                  variant="subtle"
                  borderRadius="full"
                  px={2}
                  py={0.5}
                  fontSize="10px"
                  textTransform="uppercase"
                >
                  {badgeText}
                </Badge>
              )}
            </HStack>
            <Text fontSize="xs" color="gray.500" mt={0.5}>
              {subtitle}
            </Text>
          </Box>
        </HStack>

        <HStack spacing={1.5}>
          {onLoadSample && (
            <Button
              size="xs"
              variant="ghost"
              colorScheme="indigo"
              onClick={onLoadSample}
            >
              {sampleLabel}
            </Button>
          )}
          <HStack
            bg="gray.100"
            p={0.5}
            borderRadius="lg"
            spacing={0.5}
            role="tablist"
            aria-label={`${title} input mode`}
          >
            <Button
              size="xs"
              borderRadius="md"
              variant={mode === 'file' ? 'solid' : 'ghost'}
              bg={mode === 'file' ? 'white' : 'transparent'}
              color={mode === 'file' ? 'gray.900' : 'gray.600'}
              boxShadow={mode === 'file' ? 'xs' : 'none'}
              onClick={() => onModeChange('file')}
              role="tab"
              aria-selected={mode === 'file'}
            >
              File
            </Button>
            <Button
              size="xs"
              borderRadius="md"
              variant={mode === 'text' ? 'solid' : 'ghost'}
              bg={mode === 'text' ? 'white' : 'transparent'}
              color={mode === 'text' ? 'gray.900' : 'gray.600'}
              boxShadow={mode === 'text' ? 'xs' : 'none'}
              onClick={() => onModeChange('text')}
              role="tab"
              aria-selected={mode === 'text'}
            >
              Paste Text
            </Button>
          </HStack>
        </HStack>
      </Flex>

      {mode === 'file' ? (
        <Box>
          <input
            ref={inputRef}
            type="file"
            accept={accept}
            style={{ display: 'none' }}
            onChange={(e) => {
              const selected = e.target.files?.[0];
              if (selected) onFileChange(selected);
            }}
          />
          {file ? (
            <Flex
              align="center"
              justify="space-between"
              p={4}
              borderRadius="xl"
              borderWidth="1px"
              borderColor="brand.200"
              bg="brand.50"
            >
              <HStack spacing={3} minW={0}>
                <Flex
                  w={9}
                  h={9}
                  borderRadius="lg"
                  bg="white"
                  color="brand.600"
                  align="center"
                  justify="center"
                  boxShadow="xs"
                >
                  <DocumentIcon size={5} />
                </Flex>
                <Box minW={0}>
                  <Text
                    fontSize="sm"
                    fontWeight="600"
                    color="gray.900"
                    noOfLines={1}
                  >
                    {file.name}
                  </Text>
                  <Text fontSize="xs" color="gray.600">
                    {formatBytes(file.size)} · Ready to audit
                  </Text>
                </Box>
              </HStack>
              <IconButton
                aria-label={`Remove ${file.name}`}
                icon={<XCircleIcon size={4} />}
                size="sm"
                variant="ghost"
                colorScheme="gray"
                onClick={() => {
                  onFileChange(null);
                  if (inputRef.current) inputRef.current.value = '';
                }}
              />
            </Flex>
          ) : (
            <Flex
              role="button"
              tabIndex={0}
              aria-label={`Upload ${title}`}
              onClick={() => inputRef.current?.click()}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault();
                  inputRef.current?.click();
                }
              }}
              onDragOver={(e) => {
                e.preventDefault();
                setIsDragging(true);
              }}
              onDragLeave={() => setIsDragging(false)}
              onDrop={handleDrop}
              direction="column"
              align="center"
              justify="center"
              textAlign="center"
              py={7}
              px={4}
              borderRadius="xl"
              borderWidth="2px"
              borderStyle="dashed"
              borderColor={isDragging ? 'brand.500' : 'gray.300'}
              bg={isDragging ? 'brand.50' : 'gray.50'}
              cursor="pointer"
              transition="all 0.15s ease"
              _hover={{
                borderColor: 'brand.400',
                bg: 'brand.50',
              }}
              _focusVisible={{
                outline: '2px solid',
                outlineColor: 'brand.500',
                outlineOffset: '2px',
              }}
            >
              <VStack spacing={2}>
                <Flex
                  w={11}
                  h={11}
                  borderRadius="full"
                  bg="white"
                  color="brand.600"
                  align="center"
                  justify="center"
                  boxShadow="sm"
                >
                  <UploadCloudIcon size={5} />
                </Flex>
                <Text fontSize="sm" fontWeight="600" color="gray.800">
                  Drag &amp; drop file here, or{' '}
                  <Text as="span" color="brand.600" textDecoration="underline">
                    browse
                  </Text>
                </Text>
                <Text fontSize="xs" color="gray.500">
                  {acceptLabel}
                </Text>
              </VStack>
            </Flex>
          )}
        </Box>
      ) : (
        <Box>
          <Textarea
            value={textValue}
            onChange={(e) => onTextChange(e.target.value)}
            placeholder={placeholder}
            rows={7}
            resize="vertical"
            bg="gray.50"
            borderColor="gray.300"
            borderRadius="xl"
            fontSize="sm"
            _focus={{
              bg: 'white',
              borderColor: 'brand.500',
              boxShadow: '0 0 0 1px #4F46E5',
            }}
          />
          <Flex justify="space-between" mt={1.5}>
            <Text fontSize="xs" color="gray.500">
              {textValue.trim()
                ? `${textValue.trim().split(/\s+/).length} words`
                : 'Paste plain text directly'}
            </Text>
            {textValue && (
              <Button
                size="xs"
                variant="link"
                colorScheme="gray"
                onClick={() => onTextChange('')}
              >
                Clear
              </Button>
            )}
          </Flex>
        </Box>
      )}
    </Box>
  );
}
