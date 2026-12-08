import {
  AlertCircleIcon,
  CheckCircleIcon,
  FileCodeIcon,
  HistoryIcon,
  RefreshIcon,
} from './Icons';
import './AnalysisHistory.css';

function formatTimestamp(isoString) {
  if (!isoString) return 'Unknown date';
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return isoString;
  return date.toLocaleString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function AnalysisHistory({
  items,
  isLoading,
  error,
  selectedId,
  loadingItemId,
  onSelectItem,
  onRefresh,
}) {
  return (
    <section id="history" className="history-section">
      <div className="history-header-row">
        <h2 className="section-heading">Analysis History</h2>
        <button
          type="button"
          className="btn btn-secondary history-refresh-btn"
          onClick={onRefresh}
          disabled={isLoading}
        >
          <RefreshIcon size={14} />
          <span>{isLoading ? 'Loading...' : 'Refresh'}</span>
        </button>
      </div>

      {error && (
        <div className="history-error-banner" role="status">
          <AlertCircleIcon size={18} />
          <span>{error}</span>
        </div>
      )}

      {!error && !isLoading && items.length === 0 && (
        <div className="section-card history-empty">
          <div className="history-empty-icon">
            <HistoryIcon size={20} />
          </div>
          <h3 className="history-empty-title">No previous analyses stored</h3>
          <p className="history-empty-text">
            Completed Python test generation runs are saved automatically in the
            local database and will appear here across restarts.
          </p>
        </div>
      )}

      {items.length > 0 && (
        <div className="history-list">
          {items.map((item) => {
            const isSelected = selectedId === item.id;
            const isInspecting = loadingItemId === item.id;
            const isCompleted = item.status === 'completed';
            const isPartial = item.status === 'partial_failed';

            return (
              <article
                key={item.id}
                className={`history-item ${isSelected ? 'is-selected' : ''}`}
              >
                <div className="history-item-main">
                  <div className="history-item-icon">
                    <FileCodeIcon size={18} />
                  </div>

                  <div className="history-item-meta">
                    <div className="history-item-title-row">
                      <span className="history-item-filename">
                        {item.filename}
                      </span>
                      <span className="history-item-id">#{item.id}</span>
                      <span
                        className={`history-status-pill ${
                          isCompleted ? 'completed' : isPartial ? 'partial' : 'failed'
                        }`}
                      >
                        {isCompleted ? (
                          <CheckCircleIcon size={12} />
                        ) : isPartial ? (
                          <AlertCircleIcon size={12} />
                        ) : (
                          <AlertCircleIcon size={12} />
                        )}
                        <span>
                          {item.run_type === 'project_zip' ? 'Project ZIP · ' : ''}
                          {item.status}
                        </span>
                      </span>
                    </div>
                    <span className="history-item-date">
                      {formatTimestamp(item.created_at)}
                    </span>
                  </div>
                </div>

                <div className="history-item-right">
                  {isCompleted || isPartial ? (
                    <div className="history-metrics">
                      <div className="history-metric">
                        <span className="history-metric-label">Coverage</span>
                        <span className="history-metric-value">
                          {item.coverage == null ? 'N/A' : `${item.coverage}%`}
                        </span>
                      </div>
                      <div className="history-metric">
                        <span className="history-metric-label">Mutation</span>
                        <span className="history-metric-value">
                          {item.mutation_score == null
                            ? 'N/A'
                            : `${item.mutation_score}%`}
                        </span>
                      </div>
                      <div className="history-metric">
                        <span className="history-metric-label">Mutants</span>
                        <span className="history-metric-value">
                          {item.killed_mutants ?? 0}/{item.total_mutants ?? 0}
                        </span>
                      </div>
                    </div>
                  ) : (
                    <span className="history-item-date">
                      Execution error recorded
                    </span>
                  )}

                  <button
                    type="button"
                    className={`btn ${
                      isSelected ? 'btn-primary' : 'btn-secondary'
                    } history-inspect-btn`}
                    onClick={() => onSelectItem(item.id)}
                    disabled={isInspecting}
                  >
                    {isInspecting
                      ? 'Loading...'
                      : isSelected
                      ? 'Viewing'
                      : 'View Results'}
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
