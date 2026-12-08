import { AlertCircleIcon, CheckCircleIcon, InfoIcon } from './Icons';
import './ProjectResultsView.css';

function metric(value, suffix = '') {
  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return 'N/A';
  }
  return `${Number(Number(value).toFixed(2))}${suffix}`;
}

function count(value) {
  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return 'N/A';
  }
  return String(Number(value));
}

function numericValue(value) {
  return value !== null && value !== undefined && Number.isFinite(Number(value));
}

function numericDelta(initial, final) {
  return numericValue(initial) && numericValue(final)
    ? Number(final) - Number(initial)
    : null;
}

function scoreDelta(value) {
  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return 'N/A';
  }
  const delta = Number(Number(value).toFixed(2));
  if (delta === 0) return 'No change';
  return `${delta > 0 ? '+' : ''}${delta} pp vs initial`;
}

function ModuleReport({ report, reportFile }) {
  if (!report) return <p>No detailed report was generated for this module.</p>;

  const { initial = {}, final = {}, summary = {} } = report;
  const survivors = Array.isArray(final.surviving_mutants)
    ? final.surviving_mutants
    : [];
  const mutationComparisonComplete =
    initial.mutation_analysis_complete === true &&
    final.mutation_analysis_complete === true &&
    numericValue(initial.total_mutants) &&
    Number(initial.total_mutants) === Number(final.total_mutants) &&
    numericValue(final.total_mutants) &&
    numericValue(initial.killed_mutants) &&
    numericValue(final.killed_mutants) &&
    numericValue(initial.surviving_mutants_count) &&
    numericValue(final.surviving_mutants_count);
  const killedDelta = numericDelta(initial.killed_mutants, final.killed_mutants);
  const survivorDelta = numericDelta(
    initial.surviving_mutants_count,
    final.surviving_mutants_count,
  );
  const coverageDelta = numericDelta(initial.coverage, final.coverage);
  const mutationScoreDelta = numericDelta(
    initial.mutation_score,
    final.mutation_score,
  );
  const survivorDeltaText =
    survivorDelta === null
      ? 'Comparison unavailable'
      : survivorDelta < 0
        ? `${Math.abs(survivorDelta)} fewer than initial`
        : survivorDelta > 0
          ? `${survivorDelta} more than initial`
          : 'No change vs initial';

  return (
    <div className="project-module-report">
      <div className="project-report-paths">
        {reportFile && (
          <span>
            Report: <code>{reportFile}</code>
          </span>
        )}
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
      {summary.error && <p className="project-module-error">{summary.error}</p>}
      {report.final && (
        <>
          <ul className="project-module-metrics">
            <li>Final tests: {summary.final_tests_count ?? final.test_count ?? 'N/A'}</li>
            <li>Coverage: {metric(final.coverage, '%')}</li>
            <li>
              Mutation analysis:{' '}
              {final.mutation_analysis_complete === true
                ? `${count(final.killed_mutants)}/${count(final.total_mutants)} killed`
                : 'incomplete'}
            </li>
          </ul>
          {mutationComparisonComplete ? (
            <div className="project-module-comparison">
              <section className="project-module-comparison-box">
                <h4>Initial Run</h4>
                <ul>
                  <li>
                    <span>Coverage</span>
                    <strong>{metric(initial.coverage, '%')}</strong>
                  </li>
                  <li>
                    <span>Mutation Score</span>
                    <strong>{metric(initial.mutation_score, '%')}</strong>
                  </li>
                  <li>
                    <span>Killed / Total Mutants</span>
                    <strong>
                      {count(initial.killed_mutants)} / {count(initial.total_mutants)}
                    </strong>
                  </li>
                  <li>
                    <span>Surviving Mutants</span>
                    <strong>{count(initial.surviving_mutants_count)}</strong>
                  </li>
                </ul>
              </section>
              <section className="project-module-comparison-box">
                <h4>After AI Improvement</h4>
                <ul>
                  <li>
                    <span>Coverage</span>
                    <strong>
                      {metric(final.coverage, '%')} (
                      {scoreDelta(coverageDelta)})
                    </strong>
                  </li>
                  <li>
                    <span>Mutation Score</span>
                    <strong>
                      {metric(final.mutation_score, '%')} (
                      {scoreDelta(mutationScoreDelta)})
                    </strong>
                  </li>
                  <li>
                    <span>Killed / Total Mutants</span>
                    <strong>
                      {count(final.killed_mutants)} / {count(final.total_mutants)}
                      {killedDelta > 0
                        ? ` (+${killedDelta} killed)`
                        : killedDelta < 0
                          ? ` (${killedDelta} vs initial)`
                          : ' (no change)'}
                    </strong>
                  </li>
                  <li>
                    <span>Surviving Mutants</span>
                    <strong>{count(final.surviving_mutants_count)}</strong>
                    <span
                      className={`project-survivor-delta ${
                        survivorDelta < 0
                          ? 'positive'
                          : survivorDelta > 0
                            ? 'negative'
                            : 'neutral'
                      }`}
                    >
                      {survivorDeltaText}
                    </span>
                  </li>
                </ul>
              </section>
            </div>
          ) : (
            <p className="project-module-comparison-unavailable">
              Before/after mutation comparison is unavailable because one run is
              incomplete or the mutant totals differ.
            </p>
          )}
        </>
      )}
      {survivors.length > 0 && (
        <div className="project-module-survivors">
          <strong>Surviving mutants</strong>
          {survivors.map((mutant, index) => (
            <pre key={mutant.id || index}>
              {mutant.diff || `${mutant.id}: ${mutant.original} -> ${mutant.mutated}`}
            </pre>
          ))}
        </div>
      )}
    </div>
  );
}

export function ProjectResultsView({ report, selectedMeta = null }) {
  if (!report) return null;

  const summary = report.summary || {};
  const modules = Array.isArray(report.modules) ? report.modules : [];
  const failedModules = Number(summary.failed_modules || 0);

  return (
    <section id="results" className="results-section animate-in">
      <div className="history-header-row">
        <h2 className="section-heading">Project Results</h2>
        <span className="history-item-date">
          {selectedMeta
            ? `Viewing saved analysis #${selectedMeta.id} (${selectedMeta.filename})`
            : report.project_name || report.filename}
        </span>
      </div>

      <div className="section-card results-card project-results-card">
        <div className="results-header">
          <div className="results-file-paths">
            <span>Project: <strong>{report.project_name || report.filename}</strong></span>
            {report.report_file && (
              <span>
                Global report: <code>{report.report_file}</code>
              </span>
            )}
          </div>
          <span className={`status-badge ${failedModules ? 'partial' : 'success'}`}>
            {failedModules ? <InfoIcon size={15} /> : <CheckCircleIcon size={15} />}
            <span>
              {failedModules
                ? `${failedModules} module(s) failed`
                : 'All modules completed'}
            </span>
          </span>
        </div>

        {report.error && (
          <div className="project-global-error" role="alert">
            <AlertCircleIcon size={18} />
            <span>{report.error}</span>
          </div>
        )}

        <div className="metrics-grid">
          <div className="metric-tile">
            <span className="metric-label">Modules</span>
            <span className="metric-value">
              {summary.successful_modules ?? 0} / {summary.total_modules ?? 0}
            </span>
            <span className="metric-delta neutral">
              {summary.failed_modules ?? 0} failed
            </span>
          </div>
          <div className="metric-tile">
            <span className="metric-label">Generated Tests</span>
            <span className="metric-value">
              {summary.total_tests_generated ?? 0}
            </span>
            <span className="metric-delta neutral">
              {summary.tests_complete
                ? `${summary.tests_passed ?? 0} passed · ${summary.tests_failed ?? 0} failed`
                : 'Some test results unavailable'}
            </span>
          </div>
          <div className="metric-tile">
            <span className="metric-label">Weighted Coverage</span>
            <span className="metric-value">
              {summary.coverage_complete
                ? metric(summary.coverage, '%')
                : 'Incomplete'}
            </span>
            <span className="metric-delta neutral">
              {summary.coverage_complete
                ? `${summary.covered_statements} / ${summary.total_statements} statements`
                : 'Coverage is not available for every module'}
            </span>
          </div>
          <div className="metric-tile">
            <span className="metric-label">Mutation Score</span>
            <span className="metric-value">
              {summary.mutation_complete
                ? metric(summary.mutation_score, '%')
                : 'Incomplete'}
            </span>
            <span className="metric-delta neutral">
              {summary.mutation_complete
                ? `${summary.killed_mutants} / ${summary.total_mutants} mutants killed`
                : 'Mutation results are incomplete or incomparable'}
            </span>
          </div>
        </div>

        <div className="project-module-table-wrap">
          <table className="project-module-table">
            <thead>
              <tr>
                <th>Module</th>
                <th>Tests</th>
                <th>Coverage</th>
                <th>Mutation Score</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {modules.map((module, index) => (
                <tr key={`${module.source_file || module.module}-${index}`}>
                  <td>
                    <details className="project-module-details">
                      <summary>
                        View report: {module.source_file || module.module}
                      </summary>
                      <ModuleReport
                        report={module.report}
                        reportFile={module.report_file}
                      />
                    </details>
                  </td>
                  <td>
                    {module.tests_passed === null || module.tests_passed === undefined
                      ? 'N/A'
                      : `${module.tests_passed} passed / ${module.tests_failed ?? 0} failed`}
                    <span className="project-test-count">
                      {module.tests ?? 0} final · {module.tests_generated ?? 0} generated
                    </span>
                  </td>
                  <td>{metric(module.coverage, '%')}</td>
                  <td>{metric(module.mutation_score, '%')}</td>
                  <td>
                    <span
                      className={`project-module-status ${
                        module.status === 'success' ? 'success' : 'failed'
                      }`}
                      title={module.error || undefined}
                    >
                      {module.status === 'success' ? 'Success' : 'Failed'}
                    </span>
                  </td>
                </tr>
              ))}
              {modules.length === 0 && (
                <tr>
                  <td colSpan="5">No module results are available.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}
