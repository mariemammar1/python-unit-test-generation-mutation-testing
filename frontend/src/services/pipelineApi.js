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

export async function runPipelineForFile(file, { signal } = {}) {
  if (!file) {
    throw new PipelineApiError('Please select a Python (.py) file first.', {
      code: 'NO_FILE',
    });
  }

  const endpoint = `${API_BASE_URL}/api/pipeline/run`;
  const formData = new FormData();
  formData.append('file', file);

  let response;
  try {
    response = await fetch(endpoint, {
      method: 'POST',
      body: formData,
      signal,
    });
  } catch (err) {
    if (err.name === 'AbortError') {
      throw err;
    }
    throw new PipelineApiError(
      'Unable to reach the backend API. Make sure a backend HTTP endpoint is running and connected (VITE_API_BASE_URL).',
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
