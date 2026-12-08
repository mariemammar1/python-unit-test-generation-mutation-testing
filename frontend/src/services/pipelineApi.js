/**
 * Isolated API integration layer for the AI Test Generator backend.
 *
 * The Python backend exposes the existing single-file endpoint and a separate
 * project ZIP endpoint.
 *
 * Endpoints:
 *   POST {API_BASE_URL}/api/pipeline/run  (multipart field `file`, .py)
 *   POST {API_BASE_URL}/api/project/run   (multipart field `file`, .zip)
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

export const PROJECT_PIPELINE_STAGES = [
  { id: 'uploading', label: 'Uploading project' },
  { id: 'extracting', label: 'Extracting ZIP' },
  { id: 'analyzing', label: 'Analyzing project' },
  { id: 'initial_test_generation', label: 'Generating tests' },
  { id: 'test_validation', label: 'Validating tests' },
  { id: 'pytest_execution', label: 'Running pytest' },
  { id: 'coverage_measurement', label: 'Measuring coverage' },
  { id: 'mutation_testing', label: 'Running mutation testing' },
  { id: 'test_improvement', label: 'Improving tests with ReAct' },
  { id: 'final_report', label: 'Generating final reports' },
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

export function createInitialProjectProgress(runId, filename) {
  return {
    run_id: runId,
    filename,
    run_type: 'project_zip',
    status: 'running',
    current_stage: 'uploading',
    error: null,
    stages: PROJECT_PIPELINE_STAGES.map((stage, index) => ({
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

async function runPipelineForUpload(
  file,
  { signal, runId, asyncMode = false } = {},
  { endpointPath, extension, uploadName }
) {
  if (!file) {
    throw new PipelineApiError(`Please select a ${uploadName} first.`, {
      code: 'NO_FILE',
    });
  }
  if (
    typeof file.name !== 'string' ||
    !file.name.trim().toLowerCase().endsWith(extension)
  ) {
    throw new PipelineApiError(`Please select a valid ${extension} file.`, {
      code: 'INVALID_FILE_TYPE',
    });
  }

  const params = new URLSearchParams();
  if (runId) params.set('run_id', runId);
  if (asyncMode) params.set('async', '1');
  const queryString = params.toString();
  const endpoint = queryString
    ? `${API_BASE_URL}${endpointPath}?${queryString}`
    : `${API_BASE_URL}${endpointPath}`;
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

export async function runPipelineForFile(file, options = {}) {
  return runPipelineForUpload(
    file,
    options,
    {
      endpointPath: '/api/pipeline/run',
      extension: '.py',
      uploadName: 'a Python (.py) file',
    }
  );
}

export async function runPipelineForProjectZip(file, options = {}) {
  return runPipelineForUpload(
    file,
    options,
    {
      endpointPath: '/api/project/run',
      extension: '.zip',
      uploadName: 'a Python project (.zip) archive',
    }
  );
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
