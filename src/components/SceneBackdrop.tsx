import React, { useEffect, useState } from 'react';

type Tab = 'source' | 'clips' | 'clipper';

const SCENES: Record<Tab, string> = {
  source: '/scene-source.jpg',
  clips: '/scene-clips.jpg',
  clipper: '/scene-clipper.jpg',
};

/**
 * Each workflow screen has its own artwork, cross-faded when the tab changes.
 * A small button hides the content so only the artwork and the credit line stay.
 * Presentation only.
 */
export const SceneBackdrop: React.FC<{ tab: Tab }> = ({ tab }) => {
  const [hidden, setHidden] = useState(false);

  // Hide-content mode is a flag on <html> so the header, tabs and panels can all react to it in CSS.
  useEffect(() => {
    document.documentElement.toggleAttribute('data-hide-content', hidden);
    return () => document.documentElement.removeAttribute('data-hide-content');
  }, [hidden]);
  useEffect(() => { setHidden(false); }, [tab]);

  // Focus mode (dark): drops the artwork and leaves a plain dark background. Remembered between visits.
  const [focus, setFocus] = useState(() => {
    try { return localStorage.getItem('ccp-focus-mode') === '1'; } catch { return false; }
  });
  useEffect(() => {
    document.documentElement.toggleAttribute('data-focus', focus);
    try { localStorage.setItem('ccp-focus-mode', focus ? '1' : '0'); } catch { /* storage unavailable */ }
    return () => document.documentElement.removeAttribute('data-focus');
  }, [focus]);

  return (
    <>
      <div className="scene-backdrop" data-scene={tab} aria-hidden="true">
        {(Object.keys(SCENES) as Tab[]).map(k => (
          <img key={k} className={k === tab ? 'scene-img-on' : ''} src={SCENES[k]} alt="" />
        ))}
        <div className="scene-backdrop-shade" />
      </div>
      <button
        type="button"
        className="scene-toggle scene-toggle-focus"
        onClick={() => setFocus(f => !f)}
        aria-pressed={focus}
        aria-label={focus ? 'Turn off focus mode' : 'Turn on focus mode'}
        title={focus ? 'Focus mode: on' : 'Focus mode (dark, no background)'}
      >
        <svg width="18" height="18" viewBox="0 0 24 24" fill={focus ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" />
        </svg>
      </button>
      <button
        type="button"
        className="scene-toggle"
        onClick={() => { setFocus(false); setHidden(h => !h); }}
        aria-pressed={hidden}
        aria-label={hidden ? 'Show content' : 'Hide content'}
        title={hidden ? 'Show content' : 'Hide content'}
      >
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z" />
          <circle cx="12" cy="12" r="3" />
          {!hidden && <path d="M3 3l18 18" />}
        </svg>
      </button>
    </>
  );
};

export default SceneBackdrop;
