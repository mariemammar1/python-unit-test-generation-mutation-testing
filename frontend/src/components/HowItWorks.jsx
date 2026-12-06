import { ActivityIcon, FileCodeIcon, ShieldCheckIcon } from './Icons';
import './HowItWorks.css';

const STEPS = [
  {
    number: 'Step 1',
    title: 'Upload your Python file',
    description:
      'Drag and drop or browse for any .py module you want to test.',
    icon: FileCodeIcon,
  },
  {
    number: 'Step 2',
    title: 'AI test generation & refinement',
    description:
      'The backend pipeline generates tests, validates syntax, runs pytest, and improves weak spots.',
    icon: ShieldCheckIcon,
  },
  {
    number: 'Step 3',
    title: 'Coverage & mutation report',
    description:
      'Inspect initial vs. improved coverage and mutation scores once execution completes.',
    icon: ActivityIcon,
  },
];

export function HowItWorks() {
  return (
    <section id="how-it-works" className="how-section">
      <h2 className="section-heading">How it works</h2>

      <div className="steps-grid">
        {STEPS.map((step) => {
          const Icon = step.icon;
          return (
            <article key={step.number} className="step-card">
              <div className="step-header">
                <div className="step-icon">
                  <Icon size={18} />
                </div>
                <span className="step-number">{step.number}</span>
              </div>
              <h3 className="step-title">{step.title}</h3>
              <p className="step-desc">{step.description}</p>
            </article>
          );
        })}
      </div>
    </section>
  );
}
