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
  createInitialProgress,
  fetchAnalysisDetails,
  fetchAnalysisHistory,
  fetchPipelineProgress,
  runPipelineForFile,
} from './services/pipelineApi';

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
    setProgress(createInitialProgress(runId, selectedFile.name));

    let pollStopped = false;
    const syncProgress = async () => {
      if (pollStopped) return null;
      const snapshot = await fetchPipelineProgress(runId);
      if (snapshot && !pollStopped) {
        setProgress(snapshot);
      }
      return snapshot;
    };

    const pollTimer = setInterval(syncProgress, 400);

    try {
      const result = await runPipelineForFile(selectedFile, {
        signal: controller.signal,
        runId,
      });
      pollStopped = true;
      clearInterval(pollTimer);

      const finalSnapshot = await fetchPipelineProgress(runId);
      if (finalSnapshot) {
        setProgress(finalSnapshot);
      }

      setReport(result);
      await loadHistory();
    } catch (err) {
      pollStopped = true;
      clearInterval(pollTimer);

      if (err.name === 'AbortError') {
        setProgress((prev) =>
          markActiveStageFailed(prev, 'Pipeline execution cancelled by user.')
        );
        setError({
          code: 'CANCELLED',
          message: 'Pipeline execution was cancelled.',
        });
      } else {
        const message = err.message || 'An unexpected error occurred.';
        const finalSnapshot = await fetchPipelineProgress(runId);
        if (finalSnapshot && finalSnapshot.status === 'failed') {
          setProgress(finalSnapshot);
        } else {
          setProgress((prev) => markActiveStageFailed(prev, message));
        }
        setError({
          code: err.code || 'API_ERROR',
          message,
        });
        await loadHistory();
      }
    } finally {
      pollStopped = true;
      clearInterval(pollTimer);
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
        setSelectedHistoryMeta({ id: item.id, filename: item.filename });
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
          selectedFile={selectedFile}
          onFileSelect={handleFileSelect}
          onFileRemove={handleFileRemove}
          onGenerate={handleGenerate}
          isRunning={isRunning}
        />

        <ExecutionStatus
          isRunning={isRunning}
          fileName={selectedFile?.name}
          progress={progress}
          error={error}
          onDismiss={() => {
            setError(null);
            setProgress(null);
          }}
          onCancel={handleCancel}
        />

        <HowItWorks />

        <ResultsView report={report} selectedMeta={selectedHistoryMeta} />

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
