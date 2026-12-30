import {
  Badge,
  Box,
  Button,
  Drawer,
  DrawerBody,
  DrawerCloseButton,
  DrawerContent,
  DrawerHeader,
  DrawerOverlay,
  Flex,
  HStack,
  Spinner,
  Text,
  VStack,
} from '@chakra-ui/react';
import { DocumentIcon } from './Icons';

function getScoreColor(score) {
  if (score >= 85) return 'green';
  if (score >= 70) return 'indigo';
  if (score >= 55) return 'orange';
  return 'red';
}

export default function HistoryDrawer({
  isOpen,
  onClose,
  history,
  isLoading,
  onSelectAudit,
}) {
  return (
    <Drawer isOpen={isOpen} placement="right" onClose={onClose} size="sm">
      <DrawerOverlay bg="blackAlpha.400" backdropFilter="blur(2px)" />
      <DrawerContent>
        <DrawerCloseButton />
        <DrawerHeader borderBottomWidth="1px" borderColor="gray.100">
          Recent Resume Audits
        </DrawerHeader>
        <DrawerBody py={4}>
          {isLoading ? (
            <Flex justify="center" py={10}>
              <Spinner color="indigo.500" />
            </Flex>
          ) : history.length === 0 ? (
            <Box textAlign="center" py={10}>
              <Text fontSize="sm" fontWeight="600" color="gray.700">
                No saved audits yet
              </Text>
              <Text fontSize="xs" color="gray.500" mt={1}>
                Run your first resume audit to see history here.
              </Text>
            </Box>
          ) : (
            <VStack align="stretch" spacing={3}>
              {history.map((item) => (
                <Button
                  key={item.audit_id}
                  variant="outline"
                  h="auto"
                  py={3.5}
                  px={4}
                  justifyContent="space-between"
                  borderRadius="xl"
                  borderColor="gray.200"
                  _hover={{ borderColor: 'indigo.400', bg: 'indigo.50' }}
                  onClick={() => onSelectAudit(item.audit_id)}
                >
                  <HStack spacing={3} minW={0} textAlign="left">
                    <Box color="indigo.600">
                      <DocumentIcon size={5} />
                    </Box>
                    <Box minW={0}>
                      <Text fontSize="sm" fontWeight="700" color="gray.900" noOfLines={1}>
                        {item.file_name || 'Pasted Resume'}
                      </Text>
                      <HStack spacing={2} mt={0.5}>
                        <Text fontSize="xs" color="gray.500">
                          {item.score_band}
                        </Text>
                        {item.has_job_description && (
                          <Badge size="sm" colorScheme="teal" borderRadius="full">
                            + JD
                          </Badge>
                        )}
                      </HStack>
                    </Box>
                  </HStack>
                  <Badge
                    colorScheme={getScoreColor(item.overall_score)}
                    fontFamily="mono"
                    fontSize="sm"
                    px={2.5}
                    py={1}
                    borderRadius="lg"
                  >
                    {item.overall_score}
                  </Badge>
                </Button>
              ))}
            </VStack>
          )}
        </DrawerBody>
      </DrawerContent>
    </Drawer>
  );
}
