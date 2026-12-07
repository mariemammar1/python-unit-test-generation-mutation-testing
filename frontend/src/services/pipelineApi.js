/**
 * Isolated API integration layer for the AI Test Generator backend.
 *
 * The current Python backend exposes `orchestrator.pipeline_runner.PipelineRunner`
 * as a local Python class/CLI without an HTTP server. This module prepares the
 * frontend contract so a future HTTP adapter (e.g. FastAPI/Flask) can plug in
 * cleanly without modifying frontend components.
 *
 * Expected future endpoint:
 *   POST {API_BASE_URL}/api/pipeline/run
 *   Body: multipart/form-data with field `file` (.py Python source file)
 *   Response (200 OK): JSON matching `reports/final_report.json`:
 *     {
 *       source_file: string,
 *       generated_test_file: string,
 *       summary: {
 *         coverage_improvement: number,
 *         mutation_score_improvement: number,
 *         iterations: number,
 *         all_mutants_killed: boolean
 *       },
 *       initial: {
 *         coverage: number,
 *         mutation_score: number,
 *         total_mutants: number,
 *         killed_mutants: number,
 *         surviving_mutants_count: number,
 *         surviving_mutants: Array<{
 *           id: string,
 *           original: string,
 *           mutated: string,
 *           diff: string
 *         }>,
 *         iteration: number
 *       },
 *       final: { ...same shape as initial... }
 *     }
 */

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '');

export class PipelineApiError extends Error {
  constructor(message, { code = 'API_ERROR', status = null } = {}) {
    super(message);
    this.name = 'PipelineApiError';
    this.code = code;
    this.status = status;
  }
}

export function isBackendConfigured() {
  return Boolean(API_BASE_URL);
}

export const PIPELINE_STAGES = [
  { id: 'code_analysis', label: 'Code Analysis' },
  { id: 'initial_test_generation', label: 'Initial Test Generation' },
  { id: 'test_validation', label: 'Test Validation' },
  { id: 'pytest_execution', label: 'Pytest Execution' },
  { id: 'coverage_measurement', label: 'Coverage Measurement' },
  { id: 'mutation_testing', label: 'Mutation Testing' },
  { id: 'test_improvement', label: 'ReAct Test Improvement' },
  { id: 'final_report', label: 'Final Report' },
];

export function createInitialProgress(runId, filename) {
  return {
    run_id: runId,
    filename,
    status: 'running',
    current_stage: 'code_analysis',
    error: null,
    stages: PIPELINE_STAGES.map((stage, index) => ({
      id: stage.id,
      label: stage.label,
      status: index === 0 ? 'running' : 'pending',
      detail: null,
      error: null,
    })),
  };
}

export async function checkBackendHealth({ signal } = {}) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/health`, { signal });
    const contentType = response.headers.get('content-type') || '';
    if (!response.ok || !contentType.includes('application/json')) {
      return false;
    }
    const data = await response.json();
    return data?.status === 'ok';
  } catch {
    return false;
  }
}

export async function runPipelineForFile(file, { signal, runId, asyncMode = false } = {}) {
  if (!file) {
    throw new PipelineApiError('Please select a Python (.py) file first.', {
      code: 'NO_FILE',
    });
  }

  const params = new URLSearchParams();
  if (runId) params.set('run_id', runId);
  if (asyncMode) params.set('async', '1');
  const queryString = params.toString();
  const endpoint = queryString
    ? `${API_BASE_URL}/api/pipeline/run?${queryString}`
    : `${API_BASE_URL}/api/pipeline/run`;
  const formData = new FormData();
  formData.append('file', file);

  const headers = {};
  if (runId) headers['X-Run-Id'] = runId;
  if (asyncMode) headers['X-Async-Run'] = 'true';

  let response;
  try {
    response = await fetch(endpoint, {
      method: 'POST',
      headers: Object.keys(headers).length ? headers : undefined,
      body: formData,
      signal,
    });
  } catch (err) {
    if (err.name === 'AbortError') {
      throw err;
    }
    throw new PipelineApiError(
      'Unable to reach the backend API. Make sure `api_server.py` is running and connected (VITE_API_BASE_URL).',
      { code: 'BACKEND_UNREACHABLE' }
    );
  }

  const contentType = response.headers.get('content-type') || '';
  if (!contentType.includes('application/json')) {
    throw new PipelineApiError(
      'Unable to reach the backend HTTP bridge at /api/pipeline/run. Make sure `api_server.py` is running.',
      { code: 'BACKEND_NOT_EXPOSED', status: response.status }
    );
  }

  const payload = await response.json();

  if (!response.ok) {
    throw new PipelineApiError(
      payload?.detail || payload?.error || `Pipeline request failed (HTTP ${response.status}).`,
      { code: 'PIPELINE_FAILED', status: response.status }
    );
  }

  return payload;
}

export async function fetchAnalysisHistory({ limit = 50, signal } = {}) {
  const endpoint = `${API_BASE_URL}/api/history?limit=${encodeURIComponent(limit)}`;
  let response;

  try {
    response = await fetch(endpoint, { signal });
  } catch (err) {
    if (err.name === 'AbortError') throw err;
    throw new PipelineApiError(
      'Unable to reach the backend history endpoint.',
      { code: 'BACKEND_UNREACHABLE' }
    );
  }

  const contentType = response.headers.get('content-type') || '';
  if (!contentType.includes('application/json')) {
    throw new PipelineApiError(
      'Backend history endpoint is not available. Start `api_server.py` to load saved analyses.',
      { code: 'BACKEND_NOT_EXPOSED', status: response.status }
    );
  }

  const payload = await response.json();
  if (!response.ok) {
    throw new PipelineApiError(
      payload?.detail || `Failed to load analysis history (HTTP ${response.status}).`,
      { code: 'HISTORY_LOAD_FAILED', status: response.status }
    );
  }

  return Array.isArray(payload?.items) ? payload.items : [];
}

export async function fetchAnalysisDetails(analysisId, { signal } = {}) {
  const endpoint = `${API_BASE_URL}/api/history/${encodeURIComponent(analysisId)}`;
  let response;

  try {
    response = await fetch(endpoint, { signal });
  } catch (err) {
    if (err.name === 'AbortError') throw err;
    throw new PipelineApiError(
      'Unable to reach the backend history endpoint.',
      { code: 'BACKEND_UNREACHABLE' }
    );
  }

  const contentType = response.headers.get('content-type') || '';
  if (!contentType.includes('application/json')) {
    throw new PipelineApiError(
      'Backend history endpoint is not available.',
      { code: 'BACKEND_NOT_EXPOSED', status: response.status }
    );
  }

  const payload = await response.json();
  if (!response.ok) {
    throw new PipelineApiError(
      payload?.detail || `Failed to load analysis #${analysisId}.`,
      { code: 'HISTORY_ITEM_FAILED', status: response.status }
    );
  }

  return payload?.item || null;
}

export async function fetchPipelineProgress(runId, { signal } = {}) {
  if (!runId) return null;
  const endpoint = `${API_BASE_URL}/api/pipeline/progress?run_id=${encodeURIComponent(runId)}`;

  let response;
  try {
    response = await fetch(endpoint, { signal });
  } catch (err) {
    if (err.name === 'AbortError') throw err;
    return { _networkError: true };
  }

  const contentType = response.headers.get('content-type') || '';
  if (response.status >= 502 && !contentType.includes('application/json')) {
    return { _networkError: true };
  }
  if (!response.ok || !contentType.includes('application/json')) {
    return null;
  }

  return response.json();
}
