import { SparklesIcon } from './Icons';
import './HeroSection.css';

export function HeroSection() {
  return (
    <section id="top" className="hero-section animate-in">
      <div className="hero-pill">
        <SparklesIcon size={14} />
        <span>Automated Unit Testing &amp; Quality Evaluation</span>
      </div>

      <h1 className="hero-title">
        Generate and Improve Your Python Tests with AI
      </h1>

      <p className="hero-description">
        Upload your Python module to automatically generate unit tests, check
        code coverage, and evaluate test strength through mutation testing — no
        technical setup required.
      </p>
    </section>
  );
}
