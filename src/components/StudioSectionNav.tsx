import React, { useEffect, useState } from 'react';
import { LayoutTemplate, Type, Captions, Music, Stamp, FileText, Rocket } from 'lucide-react';
import { useLanguage } from '../locales';

/**
 * Left-hand menu for the Auto Clipper screen.
 * Presentation only: it scrolls to the existing setting groups and highlights the one in view.
 */
interface NavItem {
  key: string;
  label: string;
  icon: React.ReactNode;
  /** Ids of the setting groups this entry covers. The first one is the scroll target. */
  ids: string[];
}

const ICON_SIZE = 16;

export const StudioSectionNav: React.FC = () => {
  const { t } = useLanguage();
  const [activeKey, setActiveKey] = useState('canvas');

  const items: NavItem[] = [
    { key: 'canvas', label: t.studio.navCanvas, icon: <LayoutTemplate size={ICON_SIZE} />, ids: ['canvas', 'facecam'] },
    { key: 'title', label: t.studio.navTitle, icon: <Type size={ICON_SIZE} />, ids: ['title-banner'] },
    { key: 'subtitles', label: t.studio.navSubtitles, icon: <Captions size={ICON_SIZE} />, ids: ['subtitles'] },
    { key: 'audio', label: t.studio.navAudio, icon: <Music size={ICON_SIZE} />, ids: ['bgm', 'sfx', 'audio-boost'] },
    { key: 'watermark', label: t.studio.navWatermark, icon: <Stamp size={ICON_SIZE} />, ids: ['watermark'] },
    { key: 'files', label: t.studio.navFiles, icon: <FileText size={ICON_SIZE} />, ids: ['filename', 'batch-titles'] },
    { key: 'export', label: t.studio.navExport, icon: <Rocket size={ICON_SIZE} />, ids: ['export-mode', 'checklist', 'hw'] },
  ];

  useEffect(() => {
    const onScroll = () => {
      const threshold = 140;
      let current = items[0].key;
      for (const item of items) {
        const el = document.getElementById(`studio-sec-${item.ids[0]}`);
        if (el && el.getBoundingClientRect().top <= threshold) current = item.key;
      }
      setActiveKey(current);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    return () => {
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const goTo = (item: NavItem) => {
    document.getElementById(`studio-sec-${item.ids[0]}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    setActiveKey(item.key);
  };

  return (
    <nav className="studio-section-nav" aria-label={t.studio.navLabel}>
      <div className="studio-section-nav-title">{t.studio.navLabel}</div>
      {items.map(item => (
        <button
          key={item.key}
          type="button"
          className={`studio-section-nav-item${activeKey === item.key ? ' active' : ''}`}
          onClick={() => goTo(item)}
          aria-current={activeKey === item.key ? 'true' : undefined}
        >
          <span className="studio-section-nav-icon">{item.icon}</span>
          <span>{item.label}</span>
        </button>
      ))}
    </nav>
  );
};
