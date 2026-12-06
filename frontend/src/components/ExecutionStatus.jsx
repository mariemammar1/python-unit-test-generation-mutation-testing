import { AlertCircleIcon, CloseIcon, InfoIcon } from './Icons';
import './ExecutionStatus.css';

const PIPELINE_STAGES = [
  'Code Analysis',
  'Initial Test Generation',
  'Test Validation',
  'Pytest Execution',
  'Coverage Measurement',
  'Mutation Testing',
  'Final Report',
];

export function ExecutionStatus({
  isRunning,
  fileName,
  error,
  onDismissError,
  onCancel,
}) {
  if (!isRunning && !error) {
    return null;
  }

  if (isRunning) {
    return (
      <section
        className="status-card status-loading animate-in"
        aria-live="polite"
      >
        <div className="status-row">
          <div className="status-lead">
            <span className="status-spinner" aria-hidden="true" />
            <div>
              <h3 className="status-title">
                Running pipeline for <code>{fileName}</code>
              </h3>
              <p className="status-message">
                Waiting for the backend workflow to generate tests, measure
                coverage, and evaluate mutations...
              </p>
            </div>
          </div>

          {onCancel && (
            <button
              type="button"
              className="btn btn-ghost"
              onClick={onCancel}
            >
              Cancel
            </button>
          )}
        </div>

        <div className="status-stages" aria-label="Backend pipeline stages">
          {PIPELINE_STAGES.map((stage) => (
            <span key={stage} className="stage-chip">
              {stage}
            </span>
          ))}
        </div>
      </section>
    );
  }

  const isNotConnected =
    error.code === 'BACKEND_NOT_EXPOSED' || error.code === 'BACKEND_UNREACHABLE';

  return (
    <section
      className={`status-card animate-in ${
        isNotConnected ? 'status-warning' : 'status-error'
      }`}
      role="alert"
    >
      <div className="status-row">
        <div className="status-lead">
          <span
            className={
              isNotConnected ? 'status-icon-warning' : 'status-icon-error'
            }
          >
            {isNotConnected ? (
              <InfoIcon size={20} />
            ) : (
              <AlertCircleIcon size={20} />
            )}
          </span>
          <div>
            <h3 className="status-title">
              {isNotConnected
                ? 'Backend server not reachable'
                : 'Pipeline execution failed'}
            </h3>
            <p className="status-message">{error.message}</p>
          </div>
        </div>

        {onDismissError && (
          <button
            type="button"
            className="status-dismiss"
            onClick={onDismissError}
            aria-label="Dismiss notification"
          >
            <CloseIcon size={16} />
          </button>
        )}
      </div>
    </section>
  );
}
