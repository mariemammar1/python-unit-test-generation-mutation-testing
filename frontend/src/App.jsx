import { useRef, useState } from 'react';
import { Header } from './components/Header';
import { HeroSection } from './components/HeroSection';
import { FileUploadZone } from './components/FileUploadZone';
import { ExecutionStatus } from './components/ExecutionStatus';
import { HowItWorks } from './components/HowItWorks';
import { ResultsView } from './components/ResultsView';
import { useTheme } from './hooks/useTheme';
import { runPipelineForFile } from './services/pipelineApi';

export default function App() {
  const { theme, toggleTheme } = useTheme();
  const [selectedFile, setSelectedFile] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState(null);
  const [report, setReport] = useState(null);
  const abortControllerRef = useRef(null);

  const handleFileSelect = (file) => {
    setSelectedFile(file);
    setError(null);
    setReport(null);
  };

  const handleFileRemove = () => {
    setSelectedFile(null);
    setError(null);
  };

  const handleGenerate = async () => {
    if (!selectedFile || isRunning) return;

    const controller = new AbortController();
    abortControllerRef.current = controller;

    setIsRunning(true);
    setError(null);
    setReport(null);

    try {
      const result = await runPipelineForFile(selectedFile, {
        signal: controller.signal,
      });
      setReport(result);
    } catch (err) {
      if (err.name !== 'AbortError') {
        setError({
          code: err.code || 'API_ERROR',
          message: err.message || 'An unexpected error occurred.',
        });
      }
    } finally {
      setIsRunning(false);
      abortControllerRef.current = null;
    }
  };

  const handleCancel = () => {
    abortControllerRef.current?.abort();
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
          error={error}
          onDismissError={() => setError(null)}
          onCancel={handleCancel}
        />

        <HowItWorks />

        <ResultsView report={report} />
      </main>

      <footer className="app-footer">
        AI Test Generator &middot; Automated Python Unit Testing &amp; Mutation
        Evaluation
      </footer>
    </div>
  );
}
