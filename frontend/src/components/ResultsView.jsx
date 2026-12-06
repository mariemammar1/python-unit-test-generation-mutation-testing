import { ActivityIcon, CheckCircleIcon, InfoIcon } from './Icons';
import './ResultsView.css';

function formatDelta(value, suffix = '%') {
  const num = Number(value ?? 0);
  const sign = num > 0 ? '+' : '';
  return `${sign}${num}${suffix}`;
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
            <span className="metric-value">{final.coverage ?? 0}%</span>
            <span className="metric-delta">
              {formatDelta(summary.coverage_improvement)} vs initial
            </span>
          </div>

          <div className="metric-tile">
            <span className="metric-label">Final Mutation Score</span>
            <span className="metric-value">{final.mutation_score ?? 0}%</span>
            <span className="metric-delta">
              {formatDelta(summary.mutation_score_improvement)} vs initial
            </span>
          </div>

          <div className="metric-tile">
            <span className="metric-label">Mutants Killed</span>
            <span className="metric-value">
              {final.killed_mutants ?? 0} / {final.total_mutants ?? 0}
            </span>
            <span className="metric-delta">
              {final.surviving_mutants_count ?? 0} surviving
            </span>
          </div>

          <div className="metric-tile">
            <span className="metric-label">ReAct Iterations</span>
            <span className="metric-value">{summary.iterations ?? 0}</span>
            <span className="metric-delta">Improvement cycles</span>
          </div>
        </div>

        <div className="comparison-grid">
          <div className="comparison-box">
            <h3 className="comparison-title">Initial Run</h3>
            <ul className="comparison-list">
              <li>
                <span>Coverage</span>
                <strong>{initial.coverage ?? 0}%</strong>
              </li>
              <li>
                <span>Mutation Score</span>
                <strong>{initial.mutation_score ?? 0}%</strong>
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
            </ul>
          </div>

          <div className="comparison-box">
            <h3 className="comparison-title">After AI Improvement</h3>
            <ul className="comparison-list">
              <li>
                <span>Coverage</span>
                <strong>{final.coverage ?? 0}%</strong>
              </li>
              <li>
                <span>Mutation Score</span>
                <strong>{final.mutation_score ?? 0}%</strong>
              </li>
              <li>
                <span>Killed / Total Mutants</span>
                <strong>
                  {final.killed_mutants ?? 0} / {final.total_mutants ?? 0}
                </strong>
              </li>
              <li>
                <span>Surviving Mutants</span>
                <strong>{final.surviving_mutants_count ?? 0}</strong>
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
