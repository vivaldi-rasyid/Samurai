import React from 'react';
import { LayoutTemplate, Type, Captions, Music, Stamp, FileText, Rocket } from 'lucide-react';
import { useLanguage } from '../locales';

/**
 * Left-hand menu for the Auto Clipper screen.
 * Presentation only: it chooses which existing setting groups are shown (the rest stay mounted, just hidden).
 */
interface NavItem {
  key: StudioSectionKey;
  label: string;
  icon: React.ReactNode;
  /** Ids of the setting groups this entry shows (see friendly.css). */
  ids: string[];
}

const ICON_SIZE = 16;

export type StudioSectionKey = 'canvas' | 'title' | 'subtitles' | 'audio' | 'watermark' | 'files' | 'export';

interface StudioSectionNavProps {
  activeKey: StudioSectionKey;
  onChange: (key: StudioSectionKey) => void;
}

export const StudioSectionNav: React.FC<StudioSectionNavProps> = ({ activeKey, onChange }) => {
  const { t } = useLanguage();

  const items: NavItem[] = [
    { key: 'canvas', label: t.studio.navCanvas, icon: <LayoutTemplate size={ICON_SIZE} />, ids: ['canvas', 'facecam'] },
    { key: 'title', label: t.studio.navTitle, icon: <Type size={ICON_SIZE} />, ids: ['title-banner'] },
    { key: 'subtitles', label: t.studio.navSubtitles, icon: <Captions size={ICON_SIZE} />, ids: ['subtitles'] },
    { key: 'audio', label: t.studio.navAudio, icon: <Music size={ICON_SIZE} />, ids: ['bgm', 'sfx', 'tts', 'audio-boost'] },
    { key: 'watermark', label: t.studio.navWatermark, icon: <Stamp size={ICON_SIZE} />, ids: ['watermark'] },
    { key: 'files', label: t.studio.navFiles, icon: <FileText size={ICON_SIZE} />, ids: ['filename', 'batch-titles'] },
    { key: 'export', label: t.studio.navExport, icon: <Rocket size={ICON_SIZE} />, ids: ['export-mode', 'outro', 'checklist', 'hw'] },
  ];

  return (
    <nav className="studio-section-nav" aria-label={t.studio.navLabel}>
      <div className="studio-section-nav-title">{t.studio.navLabel}</div>
      {items.map(item => (
        <button
          key={item.key}
          type="button"
          className={`studio-section-nav-item${activeKey === item.key ? ' active' : ''}`}
          onClick={() => onChange(item.key)}
          aria-current={activeKey === item.key ? 'true' : undefined}
        >
          <span className="studio-section-nav-icon">{item.icon}</span>
          <span>{item.label}</span>
        </button>
      ))}
    </nav>
  );
};
