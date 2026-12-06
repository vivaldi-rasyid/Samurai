import React, { useEffect, useState } from 'react';

/**
 * Compact floating render bar for the Auto Clipper screen.
 * Presentation only: it mirrors the main render button (same handler / label / disabled state)
 * and hides itself while the full action bar at the bottom of the page is on screen.
 */
interface StudioRenderDockProps {
  meta: React.ReactNode;
  label: React.ReactNode;
  disabled: boolean;
  onClick: () => void;
}

export const StudioRenderDock: React.FC<StudioRenderDockProps> = ({ meta, label, disabled, onClick }) => {
  const [fullBarVisible, setFullBarVisible] = useState(false);

  useEffect(() => {
    const target = document.querySelector('.studio-bottom-action-bar');
    if (!target || typeof IntersectionObserver === 'undefined') return;
    const observer = new IntersectionObserver(([entry]) => setFullBarVisible(entry.isIntersecting), {
      threshold: 0,
    });
    observer.observe(target);
    return () => observer.disconnect();
  }, []);

  if (fullBarVisible) return null;

  return (
    <div className="studio-render-dock" role="region" aria-label="Render">
      <span className="studio-render-dock-meta">{meta}</span>
      <button type="button" className="studio-render-dock-btn" onClick={onClick} disabled={disabled}>
        {label}
      </button>
    </div>
  );
};
