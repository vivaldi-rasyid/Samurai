import type { RenderSettings } from '../types';

/**
 * Browser-rendered clips are sent to the local backend, which appends the outro
 * (hard cut, no effects) and returns the finished MP4.
 */
export async function appendOutroViaBackend(blob: Blob, settings: RenderSettings): Promise<Blob> {
  const form = new FormData();
  form.append('file', blob, 'clip.mp4');
  form.append('outro_file_path', settings.outroFilePath || '');
  if (settings.outroShowWatermark && settings.watermarkEnabled) {
    form.append('watermark_json', JSON.stringify({
      type: settings.watermarkType || 'image',
      image_path: settings.watermarkFilePath || null,
      text: settings.watermarkText || null,
      size: settings.watermarkSize ?? 20,
      opacity: (settings.watermarkOpacity ?? 80) / 100,
      x_percent: settings.watermarkX ?? 90,
      y_percent: settings.watermarkY ?? 8,
    }));
  }
  const res = await fetch('/api/append-outro', { method: 'POST', body: form });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Could not add the outro to the clip');
  }
  return await res.blob();
}

/** Mixes the title voice-over into a browser-rendered clip through the local backend. */
export async function mixVoiceViaBackend(blob: Blob, settings: RenderSettings, ttsAudioPath: string, titleText?: string): Promise<Blob> {
  const form = new FormData();
  form.append('file', blob, 'clip.mp4');
  form.append('tts_audio_path', ttsAudioPath);
  form.append('volume', String((settings.ttsVolume ?? 100) / 100));
  form.append('duck', String(settings.ttsDuck !== false));
  form.append('duck_level', String((settings.ttsDuckLevel ?? 30) / 100));
  form.append('freeze', String(Boolean(settings.ttsFreeze)));
  if (settings.ttsCenterText && titleText) form.append('center_text', titleText);
  form.append('text_case', settings.titleTextCase || 'uppercase');
  const res = await fetch('/api/mix-voice', { method: 'POST', body: form });
  if (!res.ok) throw new Error('Could not add the title voice');
  return await res.blob();
}
