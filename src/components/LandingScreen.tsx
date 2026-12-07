import React, { useState } from 'react';
import { useLanguage } from '../locales';

interface LandingScreenProps {
  onStart: (url?: string) => void;
}

/** First screen: artwork background, name, one sentence about what the app does, one action. */
export const LandingScreen: React.FC<LandingScreenProps> = ({ onStart }) => {
  const { t, language, setLanguage } = useLanguage();

  const [link, setLink] = useState('');

  return (
    <main className="landing">
      <img className="landing-bg" src="/scene-home.jpg" alt="" width={735} height={413} fetchPriority="high" />
      <div className="landing-shade" aria-hidden="true" />

      <header className="landing-top">
        <div className="landing-brand">
          <img src="/samurai-logo.png" alt="" width={40} height={40} />
          <span>Samurai</span>
        </div>
        <div className="landing-lang" role="group" aria-label="Language">
          <button type="button" className={language === 'id' ? 'on' : ''} onClick={() => setLanguage('id')}>ID</button>
          <button type="button" className={language === 'en' ? 'on' : ''} onClick={() => setLanguage('en')}>EN</button>
        </div>
      </header>

      <section className="landing-copy">
        <h1>{t.landing.headline}</h1>
        <p>{t.landing.body}</p>
        <form
          className="landing-form"
          onSubmit={e => {
            e.preventDefault();
            onStart(link.trim() || undefined);
          }}
        >
          <input
            className="landing-input"
            type="text"
            inputMode="url"
            value={link}
            onChange={e => setLink(e.target.value)}
            placeholder={t.landing.linkPlaceholder}
            aria-label={t.landing.linkLabel}
            autoFocus
          />
          <button type="submit" className="landing-cta">
            {t.landing.cta}
          </button>
        </form>
      </section>

      <footer className="landing-credit">{t.landing.credit}</footer>
    </main>
  );
};

export default LandingScreen;
