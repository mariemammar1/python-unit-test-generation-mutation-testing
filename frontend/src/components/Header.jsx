import { MoonIcon, SparklesIcon, SunIcon } from './Icons';
import './Header.css';

export function Header({ theme, onToggleTheme }) {
  const isDark = theme === 'dark';

  return (
    <header className="site-header">
      <div className="header-inner">
        <a href="#top" className="brand">
          <span className="brand-badge">
            <SparklesIcon size={18} />
          </span>
          <span>AI Test Generator</span>
        </a>

        <div className="header-actions">
          <nav className="header-nav" aria-label="Primary navigation">
            <a href="#upload" className="nav-link">
              Upload
            </a>
            <a href="#how-it-works" className="nav-link">
              How It Works
            </a>
            <a href="#results" className="nav-link">
              Results
            </a>
            <a href="#history" className="nav-link">
              History
            </a>
          </nav>

          <button
            type="button"
            className="theme-toggle"
            onClick={onToggleTheme}
            aria-label={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
            title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          >
            {isDark ? <SunIcon size={16} /> : <MoonIcon size={16} />}
            <span className="theme-toggle-text">
              {isDark ? 'Light' : 'Dark'}
            </span>
          </button>
        </div>
      </div>
    </header>
  );
}
