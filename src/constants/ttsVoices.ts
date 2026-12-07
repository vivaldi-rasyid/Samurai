/**
 * Gemini prebuilt voices, the "Auto" choice, and the free sample clips Google publishes for each voice
 * (the same ones AI Studio plays in its voice picker). Playing a sample needs no API key and spends no quota.
 * Keep AUTO_VOICE_BY_STYLE in step with backend/services/tts_service.py.
 */
export const GEMINI_VOICES: string[] = [
  'Zephyr', 'Puck', 'Charon', 'Kore', 'Fenrir', 'Leda', 'Orus', 'Aoede',
  'Callirrhoe', 'Autonoe', 'Enceladus', 'Iapetus', 'Umbriel', 'Algieba',
  'Despina', 'Erinome', 'Algenib', 'Rasalgethi', 'Laomedeia', 'Achernar',
  'Alnilam', 'Schedar', 'Gacrux', 'Pulcherrima', 'Achird', 'Zubenelgenubi',
  'Vindemiatrix', 'Sadachbia', 'Sadaltager', 'Sulafat',
];

export const AUTO_VOICE = 'auto';

/** The voice "Auto" resolves to for each speaking style. */
export const AUTO_VOICE_BY_STYLE: Record<string, string> = {
  auto: 'Kore',
  neutral: 'Kore',
  excited: 'Puck',
  dramatic: 'Charon',
  calm: 'Sulafat',
};

export const resolveVoice = (voice: string, style: string): string =>
  voice === AUTO_VOICE ? (AUTO_VOICE_BY_STYLE[style] || 'Kore') : voice;

export const voiceSampleUrl = (voice: string): string =>
  `https://www.gstatic.com/aistudio/voices/samples/${encodeURIComponent(voice)}.wav`;

const ID_WORDS = new Set('yang dan di ke dari ini itu untuk dengan tidak tak pada adalah akan saya aku kamu kita mereka ada bisa karena jadi juga sudah belum apa kenapa mengapa bagaimana gimana banget nggak gak ga orang cara rahasia kalau jika atau saat ketika lebih sangat semua hanya bukan lagi sama dia kami anda'.split(' '));
const EN_WORDS = new Set('the and of to is are was you your this that these why how what with for from not they we it be have has will can in on at as but or if when who which just more all about'.split(' '));

/** 'id' or 'en' when the words give a clear signal, otherwise null. Same rule as the backend. */
export const detectTextLanguage = (text: string): 'id' | 'en' | null => {
  const words = (text || '').toLowerCase().match(/[a-z']+/g) || [];
  const idn = words.filter(w => ID_WORDS.has(w)).length;
  const eng = words.filter(w => EN_WORDS.has(w)).length;
  return idn === eng ? null : idn > eng ? 'id' : 'en';
};
