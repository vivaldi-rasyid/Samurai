import { useState } from 'react';
import App from './App';
import { LandingScreen } from './components/LandingScreen';

const STARTED_KEY = 'samurai_started';

/**
 * Shows the landing screen first, then the app. The app stays mounted once
 * started, so going Home and back keeps the current analysis and form state.
 */
export default function Root() {
  const [started, setStarted] = useState(() => sessionStorage.getItem(STARTED_KEY) === '1');
  const [onLanding, setOnLanding] = useState(() => sessionStorage.getItem(STARTED_KEY) !== '1');

  const [pendingUrl, setPendingUrl] = useState<{ url: string; nonce: number } | null>(null);

  const start = (url?: string) => {
    if (url) setPendingUrl({ url, nonce: Date.now() });
    sessionStorage.setItem(STARTED_KEY, '1');
    setStarted(true);
    setOnLanding(false);
  };

  return (
    <>
      {onLanding && <LandingScreen onStart={start} />}
      {started && (
        <div hidden={onLanding}>
          <App onHome={() => setOnLanding(true)} initialUrl={pendingUrl} />
        </div>
      )}
    </>
  );
}
