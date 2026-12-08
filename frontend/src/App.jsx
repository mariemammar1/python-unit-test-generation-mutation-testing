import { useCallback, useEffect, useRef, useState } from 'react';
import { Header } from './components/Header';
import { HeroSection } from './components/HeroSection';
import { FileUploadZone } from './components/FileUploadZone';
import { ExecutionStatus } from './components/ExecutionStatus';
import { HowItWorks } from './components/HowItWorks';
import { ResultsView } from './components/ResultsView';
import { AnalysisHistory } from './components/AnalysisHistory';
import { useTheme } from './hooks/useTheme';
import {
  checkBackendHealth,
  createInitialProgress,
  createInitialProjectProgress,
  fetchAnalysisDetails,
  fetchAnalysisHistory,
  fetchPipelineProgress,
  runPipelineForFile,
  runPipelineForProjectZip,
} from './services/pipelineApi';
import { ProjectResultsView } from './components/ProjectResultsView';

function generateRunId() {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID();
  }
  return `run-${Date.now()}-${Math.random().toString(16).slice(2, 8)}`;
}

function markActiveStageFailed(prevProgress, errorMessage) {
  if (!prevProgress?.stages) return prevProgress;
  let failedIndex = prevProgress.stages.findIndex((s) => s.status === 'running');
  if (failedIndex === -1) {
    failedIndex = prevProgress.stages.findIndex((s) => s.status === 'pending');
  }
  if (failedIndex === -1) return prevProgress;

  return {
    ...prevProgress,
    status: 'failed',
    error: errorMessage,
    stages: prevProgress.stages.map((stage, idx) => {
      if (idx === failedIndex) {
        return { ...stage, status: 'failed', error: errorMessage };
      }
      if (idx > failedIndex && stage.status === 'pending') {
        return {
          ...stage,
          status: 'skipped',
          detail: 'Skipped due to previous failure',
        };
      }
      return stage;
    }),
  };
}

export default function App() {
  const { theme, toggleTheme } = useTheme();
  const [uploadMode, setUploadMode] = useState('single');
  const [selectedFile, setSelectedFile] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState(null);
  const [progress, setProgress] = useState(null);
  const [report, setReport] = useState(null);
  const [selectedHistoryMeta, setSelectedHistoryMeta] = useState(null);
  const [historyItems, setHistoryItems] = useState([]);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [historyError, setHistoryError] = useState(null);
  const [loadingHistoryId, setLoadingHistoryId] = useState(null);
  const abortControllerRef = useRef(null);

  const loadHistory = useCallback(async () => {
    setIsLoadingHistory(true);
    setHistoryError(null);
    try {
      const items = await fetchAnalysisHistory();
      setHistoryItems(items);
    } catch (err) {
      if (err.name !== 'AbortError') {
        setHistoryError(err.message || 'Unable to load analysis history.');
      }
    } finally {
      setIsLoadingHistory(false);
    }
  }, []);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const handleFileSelect = (file) => {
    setSelectedFile(file);
    setError(null);
    setProgress(null);
    setReport(null);
    setSelectedHistoryMeta(null);
  };

  const handleFileRemove = () => {
    setSelectedFile(null);
    setError(null);
    setProgress(null);
    setReport(null);
    setSelectedHistoryMeta(null);
  };

  const handleModeChange = (mode) => {
    if (mode === uploadMode) return;
    setUploadMode(mode);
    setSelectedFile(null);
    setError(null);
    setProgress(null);
    setReport(null);
    setSelectedHistoryMeta(null);
  };

  const handleGenerate = async () => {
    if (!selectedFile || isRunning) return;

    const controller = new AbortController();
    abortControllerRef.current = controller;
    const runId = generateRunId();

    setIsRunning(true);
    setError(null);
    setReport(null);
    setSelectedHistoryMeta(null);
    setProgress(
      uploadMode === 'project'
        ? createInitialProjectProgress(runId, selectedFile.name)
        : createInitialProgress(runId, selectedFile.name)
    );

    const waitMs = (ms) =>
      new Promise((resolve, reject) => {
        if (controller.signal.aborted) {
          reject(new DOMException('Aborted', 'AbortError'));
          return;
        }
        const onAbort = () => {
          clearTimeout(timer);
          reject(new DOMException('Aborted', 'AbortError'));
        };
        const timer = setTimeout(() => {
          controller.signal.removeEventListener('abort', onAbort);
          resolve();
        }, ms);
        controller.signal.addEventListener('abort', onAbort, { once: true });
      });

    try {
      const runUpload =
        uploadMode === 'project' ? runPipelineForProjectZip : runPipelineForFile;
      const startResponse = await runUpload(selectedFile, {
        signal: controller.signal,
        runId,
        asyncMode: true,
      });

      // Backward-compatible: if a synchronous server already returned the final report
      if (startResponse && startResponse.summary && startResponse.final) {
        const finalSnapshot = await fetchPipelineProgress(runId);
        if (finalSnapshot && !finalSnapshot._networkError) {
          setProgress(finalSnapshot);
        }
        setReport(startResponse);
        await loadHistory();
        return;
      }

      let consecutivePollFailures = 0;
      while (!controller.signal.aborted) {
        await waitMs(500);
        const snapshot = await fetchPipelineProgress(runId, {
          signal: controller.signal,
        });

        if (snapshot && snapshot._networkError) {
          consecutivePollFailures += 1;
          if (consecutivePollFailures >= 6) {
            const healthy = await checkBackendHealth({
              signal: controller.signal,
            });
            if (!healthy) {
              throw Object.assign(
                new Error(
                  'Lost connection to the backend server while the pipeline was running. Please check that `api_server.py` is running.'
                ),
                { code: 'BACKEND_UNREACHABLE' }
              );
            }
            consecutivePollFailures = 0;
          }
          continue;
        }

        if (!snapshot) {
          continue;
        }

        consecutivePollFailures = 0;
        setProgress(snapshot);

        if (
          snapshot.status === 'completed' ||
          snapshot.status === 'completed_with_errors'
        ) {
          if (snapshot.report) {
            setReport(snapshot.report);
          }
          await loadHistory();
          return;
        }

        if (snapshot.status === 'failed') {
          setError({
            code: 'PIPELINE_FAILED',
            message: snapshot.error || 'Pipeline execution failed.',
          });
          await loadHistory();
          return;
        }
      }
    } catch (err) {
      if (err.name === 'AbortError') {
        setProgress((prev) =>
          markActiveStageFailed(prev, 'Pipeline execution cancelled by user.')
        );
        setError({
          code: 'CANCELLED',
          message: 'Pipeline execution was cancelled.',
        });
      } else {
        const finalSnapshot = await fetchPipelineProgress(runId);
        if (
          finalSnapshot &&
          !finalSnapshot._networkError &&
          finalSnapshot.status === 'failed'
        ) {
          setProgress(finalSnapshot);
          setError({
            code: 'PIPELINE_FAILED',
            message: finalSnapshot.error || err.message || 'Pipeline execution failed.',
          });
        } else {
          const message = err.message || 'An unexpected error occurred.';
          setProgress((prev) => markActiveStageFailed(prev, message));
          setError({
            code: err.code || 'API_ERROR',
            message,
          });
        }
        await loadHistory();
      }
    } finally {
      setIsRunning(false);
      abortControllerRef.current = null;
    }
  };

  const handleCancel = () => {
    abortControllerRef.current?.abort();
  };

  const handleSelectHistoryItem = async (analysisId) => {
    setLoadingHistoryId(analysisId);
    setError(null);
    setProgress(null);
    try {
      const item = await fetchAnalysisDetails(analysisId);
      if (!item) return;

      if (item.report) {
        setReport(item.report);
        setSelectedHistoryMeta({
          id: item.id,
          filename: item.filename,
          run_type: item.run_type,
        });
        document.getElementById('results')?.scrollIntoView({ behavior: 'smooth' });
      } else {
        setReport(null);
        setSelectedHistoryMeta(null);
        setError({
          code: 'PIPELINE_FAILED',
          message: item.error_message || `Analysis #${item.id} failed without generating a report.`,
        });
      }
    } catch (err) {
      setError({
        code: err.code || 'API_ERROR',
        message: err.message || 'Failed to load saved analysis details.',
      });
    } finally {
      setLoadingHistoryId(null);
    }
  };

  return (
    <div className="app-shell">
      <Header theme={theme} onToggleTheme={toggleTheme} />

      <main className="main-content">
        <HeroSection />

        <FileUploadZone
          mode={uploadMode}
          onModeChange={handleModeChange}
          selectedFile={selectedFile}
          onFileSelect={handleFileSelect}
          onFileRemove={handleFileRemove}
          onGenerate={handleGenerate}
          isRunning={isRunning}
        />

        <ExecutionStatus
          isRunning={isRunning}
          fileName={selectedFile?.name}
          runType={uploadMode}
          progress={progress}
          error={error}
          onDismiss={() => {
            setError(null);
            setProgress(null);
          }}
          onCancel={handleCancel}
        />

        <HowItWorks />

        {report?.run_type === 'project_zip' ? (
          <ProjectResultsView report={report} selectedMeta={selectedHistoryMeta} />
        ) : (
          <ResultsView report={report} selectedMeta={selectedHistoryMeta} />
        )}

        <AnalysisHistory
          items={historyItems}
          isLoading={isLoadingHistory}
          error={historyError}
          selectedId={selectedHistoryMeta?.id ?? null}
          loadingItemId={loadingHistoryId}
          onSelectItem={handleSelectHistoryItem}
          onRefresh={loadHistory}
        />
      </main>

      <footer className="app-footer">
        AI Test Generator &middot; Automated Python Unit Testing &amp; Mutation
        Evaluation
      </footer>
    </div>
  );
}
