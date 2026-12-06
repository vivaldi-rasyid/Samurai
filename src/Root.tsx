import { useState } from 'react';
import App from './App';
import { LandingScreen } from './components/LandingScreen';

const STARTED_KEY = 'samurai_started';

/** Shows the landing screen once per browser tab session, then the app. */
export default function Root() {
  const [started, setStarted] = useState(() => sessionStorage.getItem(STARTED_KEY) === '1');

  if (!started) {
    return (
      <LandingScreen
        onStart={() => {
          sessionStorage.setItem(STARTED_KEY, '1');
          setStarted(true);
        }}
      />
    );
  }
  return <App />;
}
