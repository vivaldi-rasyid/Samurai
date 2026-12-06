import React, { useEffect, useRef, useState } from 'react';

type Tab = 'source' | 'clips' | 'clipper';

/**
 * Samurai artwork behind the Source and Recommended clips screens.
 * Entering Auto Clipper plays a short smoke wipe from the center, and the
 * artwork is removed while the smoke covers the screen. Presentation only.
 */
export const SceneBackdrop: React.FC<{ tab: Tab }> = ({ tab }) => {
  const showArt = tab !== 'clipper';
  const [smoke, setSmoke] = useState(false);
  const prevTab = useRef<Tab>(tab);

  useEffect(() => {
    const prev = prevTab.current;
    prevTab.current = tab;
    if (tab === 'clipper' && prev !== 'clipper') {
      setSmoke(true);
      const id = window.setTimeout(() => setSmoke(false), 1500);
      return () => window.clearTimeout(id);
    }
  }, [tab]);

  return (
    <>
      <div className={`scene-backdrop${showArt ? '' : ' scene-backdrop-off'}${smoke ? ' scene-backdrop-wipe' : ''}`} aria-hidden="true">
        <img src="/samurai-bg.jpg" alt="" />
        <div className="scene-backdrop-shade" />
      </div>
      {smoke && (
        <div className="scene-smoke" aria-hidden="true">
          <span /><span /><span /><span /><span /><span /><span />
        </div>
      )}
    </>
  );
};

export default SceneBackdrop;
