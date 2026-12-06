import React, { useState } from 'react';
import { Lock } from 'lucide-react';

interface DeveloperPasscodeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (passcode: string) => void;
  passcodeError: string;
  setPasscodeError: (err: string) => void;
}

export const DeveloperPasscodeModal: React.FC<DeveloperPasscodeModalProps> = ({
  isOpen,
  onClose,
  onSubmit,
  passcodeError,
  setPasscodeError,
}) => {
  const [passcodeInput, setPasscodeInput] = useState('');

  if (!isOpen) return null;

  const handleClose = () => {
    setPasscodeInput('');
    setPasscodeError('');
    onClose();
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(passcodeInput);
  };

  return (
    <div className="custom-confirm-modal-overlay" style={{ zIndex: 10006 }}>
      <div
        className="custom-confirm-modal-card"
        style={{
          maxWidth: '440px',
          background: '#0c0c0c',
          border: '1.5px solid #d4d4d8',
          boxShadow: 'none',
          textAlign: 'left',
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: '1px solid #34343a',
            paddingBottom: '0.75rem',
            marginBottom: '1rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Lock size={16} color="#d4d4d8" />
            <span
              style={{
                fontFamily: 'var(--font-mono)',
                fontWeight: 800,
                fontSize: '0.9rem',
                color: '#fff',
                letterSpacing: '0.04em',
              }}
            >
              VERIFIKASI AKSES
            </span>
          </div>
          <button
            type="button"
            onClick={handleClose}
            style={{
              background: 'transparent',
              border: 'none',
              color: 'var(--text-muted)',
              cursor: 'pointer',
              fontSize: '1.1rem',
            }}
            aria-label="Tutup"
          >
            ✕
          </button>
        </div>

        <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', marginBottom: '1rem', lineHeight: 1.5 }}>
          Fitur ini sedang dalam perbaikan dan pemeliharaan sistem. Masukkan passcode untuk melanjutkan:
        </p>

        <form onSubmit={handleSubmit}>
          <input
            type="password"
            placeholder="Masukkan passcode..."
            value={passcodeInput}
            onChange={(e) => {
              setPasscodeInput(e.target.value);
              setPasscodeError('');
            }}
            style={{
              width: '100%',
              padding: '0.65rem 0.8rem',
              background: '#141414',
              border: passcodeError ? '1px solid #f87171' : '1px solid #393939',
              color: '#fff',
              borderRadius: 4,
              marginBottom: '0.5rem',
              fontSize: '0.88rem',
              boxSizing: 'border-box',
            }}
            autoFocus
          />
          {passcodeError && (
            <div style={{ color: '#f87171', fontSize: '0.75rem', marginBottom: '0.75rem', fontWeight: 600 }}>
              {passcodeError}
            </div>
          )}
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.6rem', marginTop: '1rem' }}>
            <button
              type="button"
              onClick={handleClose}
              style={{
                padding: '0.5rem 1rem',
                background: '#222222',
                border: 'none',
                color: '#fff',
                borderRadius: 4,
                cursor: 'pointer',
                fontSize: '0.8rem',
              }}
            >
              Batal
            </button>
            <button
              type="submit"
              style={{
                padding: '0.5rem 1.25rem',
                background: '#d4d4d8',
                border: 'none',
                color: '#000',
                fontWeight: 700,
                borderRadius: 4,
                cursor: 'pointer',
                fontSize: '0.82rem',
              }}
            >
              Buka Akses
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
