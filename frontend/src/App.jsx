import { ChakraProvider } from '@chakra-ui/react';
import Home from './Home';
import theme from './theme';

function App() {
  return (
    <ChakraProvider theme={theme}>
      <Home />
    </ChakraProvider>
  );
}

export default App;
