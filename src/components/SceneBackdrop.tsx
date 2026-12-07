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
        className="scene-toggle"
        onClick={() => setHidden(h => !h)}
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
