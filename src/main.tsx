import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { LanguageProvider } from './locales'
import { ErrorBoundary } from './components/ErrorBoundary'
import './index.css'
import Root from './Root.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ErrorBoundary>
      <LanguageProvider>
        <Root />
      </LanguageProvider>
    </ErrorBoundary>
  </StrictMode>,
)

