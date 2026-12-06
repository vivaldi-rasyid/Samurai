import { useState } from 'react';
import App from './App';
import { LandingScreen } from './components/LandingScreen';
import { SlashTransition } from './components/SlashTransition';

const STARTED_KEY = 'samurai_started';

/**
 * Shows the landing screen first, then the app. The app stays mounted once
 * started, so going Home and back keeps the current analysis and form state.
 */
export default function Root() {
  const [started, setStarted] = useState(() => sessionStorage.getItem(STARTED_KEY) === '1');
  const [onLanding, setOnLanding] = useState(() => sessionStorage.getItem(STARTED_KEY) !== '1');

  const [pendingUrl, setPendingUrl] = useState<{ url: string; nonce: number } | null>(null);

  const [slashing, setSlashing] = useState(false);

  const enter = (url?: string) => {
    if (url) setPendingUrl({ url, nonce: Date.now() });
    sessionStorage.setItem(STARTED_KEY, '1');
    setStarted(true);
    setOnLanding(false);
  };

  // Landing to app plays a short slash cut. The app switches in just after the slash is drawn.
  const start = (url?: string) => {
    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (reduce || slashing) {
      enter(url);
      return;
    }
    setSlashing(true);
    window.setTimeout(() => enter(url), 160);
    window.setTimeout(() => setSlashing(false), 1000);
  };

  return (
    <>
      {onLanding && <LandingScreen onStart={start} />}
      {slashing && <SlashTransition />}
      {started && (
        <div hidden={onLanding}>
          <App onHome={() => setOnLanding(true)} initialUrl={pendingUrl} />
        </div>
      )}
    </>
  );
}
