import { ActivityIcon, CheckCircleIcon, InfoIcon } from './Icons';
import './ResultsView.css';

function formatNumber(value) {
  const num = Number(value ?? 0);
  if (!Number.isFinite(num)) return 0;
  return Number(num.toFixed(2));
}

function formatDelta(value, suffix = '%') {
  const num = formatNumber(value);
  if (num === 0) {
    return `No change (+0${suffix})`;
  }
  const sign = num > 0 ? '+' : '';
  return `${sign}${num}${suffix} vs initial`;
}

function deltaToneClass(value) {
  const num = Number(value ?? 0);
  if (num > 0) return 'positive';
  if (num < 0) return 'negative';
  return 'neutral';
}

function formatStopReason(reason) {
  switch (reason) {
    case 'no_surviving_mutants':
      return 'All mutants killed';
    case 'max_iterations_reached':
      return 'Max iteration budget reached';
    case 'no_improvement_possible':
      return 'Stopped: no further gain across strategies';
    case 'ollama_timeout':
      return 'Stopped due to LLM timeout';
    case 'completed':
      return 'Completed';
    default:
      return reason || 'Completed';
  }
}

export function ResultsView({ report, selectedMeta = null }) {
  if (!report) {
    return (
      <section id="results" className="results-section">
        <h2 className="section-heading">Results</h2>
        <div className="section-card results-empty">
          <div className="results-empty-icon">
            <ActivityIcon size={20} />
          </div>
          <h3 className="results-empty-title">No test report yet</h3>
          <p className="results-empty-text">
            Once your Python file is processed by a connected backend pipeline,
            code coverage, mutation scores, and before/after improvements will
            appear here.
          </p>
        </div>
      </section>
    );
  }

  const { summary = {}, initial = {}, final = {} } = report;
  const survivingMutants = final.surviving_mutants || [];
  const coverageGain =
    summary.coverage_improvement ??
    formatNumber((final.coverage ?? 0) - (initial.coverage ?? 0));
  const mutationScoreGain =
    summary.mutation_score_improvement ??
    formatNumber((final.mutation_score ?? 0) - (initial.mutation_score ?? 0));
  const mutantsKilledGain =
    summary.mutants_killed_improvement ??
    Math.max(0, (final.killed_mutants ?? 0) - (initial.killed_mutants ?? 0));
  const initialTestsCount = summary.initial_tests_count ?? initial.test_count ?? 0;
  const finalTestsCount = summary.final_tests_count ?? final.test_count ?? initialTestsCount;
  const newTestsGenerated = summary.new_tests_generated ?? 0;
  const newTestsKept =
    summary.new_tests_kept ?? Math.max(0, finalTestsCount - initialTestsCount);
  const maxIterations = summary.max_iterations ?? 3;
  const executedIterations = summary.iterations ?? 0;
  const stopReasonText = formatStopReason(summary.react_stop_reason);

  return (
    <section id="results" className="results-section animate-in">
      <div className="history-header-row">
        <h2 className="section-heading">Results</h2>
        {selectedMeta && (
          <span className="history-item-date">
            Viewing saved analysis #{selectedMeta.id} ({selectedMeta.filename})
          </span>
        )}
      </div>

      <div className="section-card results-card">
        <div className="results-header">
          <div className="results-file-paths">
            {report.source_file && (
              <span>
                Source: <code>{report.source_file}</code>
              </span>
            )}
            {report.generated_test_file && (
              <span>
                Generated tests: <code>{report.generated_test_file}</code>
              </span>
            )}
          </div>

          <span
            className={`status-badge ${
              summary.all_mutants_killed ? 'success' : 'partial'
            }`}
          >
            {summary.all_mutants_killed ? (
              <CheckCircleIcon size={15} />
            ) : (
              <InfoIcon size={15} />
            )}
            <span>
              {summary.all_mutants_killed
                ? 'All mutants killed'
                : `${final.surviving_mutants_count ?? 0} surviving mutant(s)`}
            </span>
          </span>
        </div>

        <div className="metrics-grid">
          <div className="metric-tile">
            <span className="metric-label">Final Coverage</span>
            <span className="metric-value">{formatNumber(final.coverage)}%</span>
            <span className={`metric-delta ${deltaToneClass(coverageGain)}`}>
              {formatDelta(coverageGain)}
            </span>
          </div>

          <div className="metric-tile">
            <span className="metric-label">Final Mutation Score</span>
            <span className="metric-value">{formatNumber(final.mutation_score)}%</span>
            <span className={`metric-delta ${deltaToneClass(mutationScoreGain)}`}>
              {formatDelta(mutationScoreGain)}
            </span>
          </div>

          <div className="metric-tile">
            <span className="metric-label">Mutants Killed</span>
            <span className="metric-value">
              {final.killed_mutants ?? 0} / {final.total_mutants ?? 0}
            </span>
            <span className={`metric-delta ${deltaToneClass(mutantsKilledGain)}`}>
              {mutantsKilledGain > 0
                ? `+${mutantsKilledGain} killed by ReAct (${final.surviving_mutants_count ?? 0} surviving)`
                : `${final.surviving_mutants_count ?? 0} surviving`}
            </span>
          </div>

          <div className="metric-tile">
            <span className="metric-label">ReAct Iterations</span>
            <span className="metric-value">
              {executedIterations} / {maxIterations}
            </span>
            <span className="metric-delta neutral">{stopReasonText}</span>
          </div>
        </div>

        <div className="comparison-grid">
          <div className="comparison-box">
            <h3 className="comparison-title">Initial Run</h3>
            <ul className="comparison-list">
              <li>
                <span>Coverage</span>
                <strong>{formatNumber(initial.coverage)}%</strong>
              </li>
              <li>
                <span>Mutation Score</span>
                <strong>{formatNumber(initial.mutation_score)}%</strong>
              </li>
              <li>
                <span>Killed / Total Mutants</span>
                <strong>
                  {initial.killed_mutants ?? 0} / {initial.total_mutants ?? 0}
                </strong>
              </li>
              <li>
                <span>Surviving Mutants</span>
                <strong>{initial.surviving_mutants_count ?? 0}</strong>
              </li>
              <li>
                <span>Tests Executed</span>
                <strong>{initialTestsCount}</strong>
              </li>
            </ul>
          </div>

          <div className="comparison-box">
            <h3 className="comparison-title">After AI Improvement</h3>
            <ul className="comparison-list">
              <li>
                <span>Coverage</span>
                <strong>
                  {formatNumber(final.coverage)}% ({coverageGain >= 0 ? '+' : ''}
                  {formatNumber(coverageGain)}%)
                </strong>
              </li>
              <li>
                <span>Mutation Score</span>
                <strong>
                  {formatNumber(final.mutation_score)}% ({mutationScoreGain >= 0 ? '+' : ''}
                  {formatNumber(mutationScoreGain)}%)
                </strong>
              </li>
              <li>
                <span>Killed / Total Mutants</span>
                <strong>
                  {final.killed_mutants ?? 0} / {final.total_mutants ?? 0}
                  {mutantsKilledGain > 0 ? ` (+${mutantsKilledGain} added)` : ''}
                </strong>
              </li>
              <li>
                <span>Surviving Mutants</span>
                <strong>{final.surviving_mutants_count ?? 0}</strong>
              </li>
              <li>
                <span>Tests Kept / Generated</span>
                <strong>
                  {finalTestsCount} total (+{newTestsKept} kept / {newTestsGenerated} generated)
                </strong>
              </li>
            </ul>
          </div>
        </div>

        {survivingMutants.length > 0 && (
          <div className="survivors-box">
            <h3 className="survivors-title">Surviving Mutants</h3>
            {survivingMutants.map((mutant) => (
              <pre key={mutant.id} className="mutant-diff">
                {mutant.diff || `${mutant.id}: ${mutant.original} -> ${mutant.mutated}`}
              </pre>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
