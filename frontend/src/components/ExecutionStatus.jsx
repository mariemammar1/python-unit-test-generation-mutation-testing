import {
  AlertCircleIcon,
  CheckCircleIcon,
  CloseIcon,
  InfoIcon,
  SkipIcon,
} from './Icons';
import './ExecutionStatus.css';

const STATUS_LABELS = {
  pending: 'Pending',
  running: 'Running',
  success: 'Success',
  failed: 'Failed',
  skipped: 'Skipped',
};

function StageStatusIcon({ status }) {
  if (status === 'running') {
    return <span className="stepper-spinner" aria-hidden="true" />;
  }
  if (status === 'success') {
    return <CheckCircleIcon size={17} />;
  }
  if (status === 'failed') {
    return <AlertCircleIcon size={17} />;
  }
  if (status === 'skipped') {
    return <SkipIcon size={16} />;
  }
  return <span className="stepper-dot" aria-hidden="true" />;
}

export function ExecutionStatus({
  isRunning,
  fileName,
  runType = 'single',
  progress,
  error,
  onDismiss,
  onCancel,
}) {
  if (!isRunning && !error && !progress) {
    return null;
  }

  const isNotConnected =
    error?.code === 'BACKEND_NOT_EXPOSED' ||
    error?.code === 'BACKEND_UNREACHABLE';

  const stages = progress?.stages || [];
  const totalStages = stages.length;
  const completedStages = stages.filter(
    (s) => s.status === 'success' || s.status === 'skipped'
  ).length;
  const progressPercent =
    totalStages > 0 ? Math.round((completedStages / totalStages) * 100) : 0;

  const isCompleted =
    !isRunning &&
    !error &&
    ['completed', 'completed_with_errors'].includes(progress?.status);
  const completedWithErrors = progress?.status === 'completed_with_errors';
  const isFailed = !isRunning && (Boolean(error) || progress?.status === 'failed');

  let cardClass = 'status-card animate-in ';
  if (isRunning) {
    cardClass += 'status-loading';
  } else if (isNotConnected) {
    cardClass += 'status-warning';
  } else if (completedWithErrors) {
    cardClass += 'status-warning';
  } else if (isFailed) {
    cardClass += 'status-error';
  } else if (isCompleted) {
    cardClass += 'status-success';
  }

  return (
    <section
      className={cardClass}
      aria-live="polite"
      role={isFailed ? 'alert' : undefined}
    >
      <div className="status-row">
        <div className="status-lead">
          {isRunning && <span className="status-spinner" aria-hidden="true" />}

          {!isRunning && isCompleted && !completedWithErrors && (
            <span className="status-icon-success">
              <CheckCircleIcon size={20} />
            </span>
          )}

          {!isRunning && completedWithErrors && (
            <span className="status-icon-warning">
              <InfoIcon size={20} />
            </span>
          )}

          {!isRunning && isFailed && (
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
          )}

          <div>
            <h3 className="status-title">
              {isRunning && (
                <>
                  Running {runType === 'project' ? 'project analysis' : 'pipeline'} for{' '}
                  <code>{fileName || progress?.filename}</code>
                </>
              )}
              {isCompleted && (
                <>
                  {completedWithErrors
                    ? 'Project processing finished with module failures for '
                    : runType === 'project'
                      ? 'Project processing completed for '
                      : 'Pipeline completed for '}
                  <code>{progress?.filename || fileName}</code>
                </>
              )}
              {isFailed &&
                (isNotConnected
                  ? 'Backend server not reachable'
                  : 'Pipeline execution failed')}
            </h3>

            <p className="status-message">
              {isRunning &&
                (runType === 'project'
                  ? 'Tracking ZIP extraction, module analysis, test generation, execution, and evaluation.'
                  : 'Tracking each workflow phase as tests are generated, validated, executed, and evaluated.')}
              {isCompleted &&
                (completedWithErrors
                  ? 'Processing continued across modules. Failed modules and unavailable metrics are identified in the project report.'
                  : runType === 'project'
                    ? 'All project modules finished. Per-module results and comparable global metrics are displayed below.'
                    : 'All required pipeline stages finished. Full metrics are displayed below.')}
              {isFailed &&
                (error?.message ||
                  progress?.error ||
                  'An error occurred while running the pipeline.')}
            </p>
          </div>
        </div>

        {isRunning && onCancel && (
          <button type="button" className="btn btn-ghost" onClick={onCancel}>
            Cancel
          </button>
        )}

        {!isRunning && onDismiss && (
          <button
            type="button"
            className="status-dismiss"
            onClick={onDismiss}
            aria-label="Dismiss pipeline status"
          >
            <CloseIcon size={16} />
          </button>
        )}
      </div>

      {stages.length > 0 && (
        <>
          <div className="progress-summary-bar">
            <div className="progress-summary-meta">
              <span>
                {completedStages} of {totalStages} stages completed
              </span>
              <span>{progressPercent}%</span>
            </div>
            <div
              className="progress-track"
              role="progressbar"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={progressPercent}
            >
              <div
                className={`progress-fill ${
                  completedWithErrors
                    ? 'is-partial'
                    : isCompleted
                      ? 'is-success'
                      : isFailed
                        ? 'is-failed'
                        : ''
                }`}
                style={{ width: `${progressPercent}%` }}
              />
            </div>
          </div>

          <ol className="pipeline-stepper" aria-label="Pipeline stage progress">
            {stages.map((stage, index) => (
              <li
                key={stage.id}
                className={`stepper-item status-${stage.status}`}
              >
                <div className="stepper-left">
                  <span className="stepper-icon">
                    <StageStatusIcon status={stage.status} />
                  </span>
                  <div className="stepper-content">
                    <span className="stepper-title">
                      {index + 1}. {stage.label}
                    </span>
                    {stage.detail && (
                      <span className="stepper-detail">{stage.detail}</span>
                    )}
                    {stage.error && (
                      <span className="stepper-error-text">{stage.error}</span>
                    )}
                  </div>
                </div>

                <span className={`stepper-badge ${stage.status}`}>
                  {STATUS_LABELS[stage.status] || stage.status}
                </span>
              </li>
            ))}
          </ol>
        </>
      )}
    </section>
  );
}
