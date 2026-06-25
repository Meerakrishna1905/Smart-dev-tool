import { useState } from "react";
import { Layout } from "./components/Layout";
import { Dashboard } from "./pages/Dashboard";
import { Results } from "./pages/Results";
import { CodeGen } from "./pages/CodeGen";
import { History } from "./pages/History";
import { apiService } from "./services/api";
import type { AnalyzeResponse, HistoryItem } from "./services/api";

function App() {
  const [activeView, setActiveView] = useState<string>("dashboard");
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [analysisData, setAnalysisData] = useState<AnalyzeResponse | null>(null);
  const [preferredLanguage, setPreferredLanguage] = useState<string>("python");
  const [docUrl, setDocUrl] = useState<string>("");
  const [selectedEndpointIds, setSelectedEndpointIds] = useState<number[]>([]);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async (
    url: string,
    useCaseText: string,
    prefLang: string
  ) => {
    setIsLoading(true);
    setError(null);
    setPreferredLanguage(prefLang);
    setDocUrl(url);
    try {
      const result = await apiService.analyze({
        doc_url: url,
        use_case: useCaseText,
      });
      setAnalysisData(result);
      setActiveView("results");
    } catch (err: any) {
      console.error(err);
      setError(
        err.response?.data?.detail ||
          "An error occurred while connecting to the server or analyzing the API documentation."
      );
      setActiveView("dashboard");
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectHistory = async (item: HistoryItem) => {
    setIsLoading(true);
    setError(null);
    setDocUrl(item.url);
    const defaultUseCase = "General API client integration";
    try {
      const result = await apiService.analyze({
        doc_url: item.url,
        use_case: defaultUseCase,
      });
      setAnalysisData(result);
      setActiveView("results");
    } catch (err: any) {
      console.error(err);
      setError("Failed to retrieve selected documentation details.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleProceedToCodeGen = (ids: number[]) => {
    setSelectedEndpointIds(ids);
    setActiveView("codegen");
  };

  return (
    <Layout activeView={activeView} setActiveView={setActiveView}>
      {error && activeView === "dashboard" && (
        <div className="max-w-4xl mx-auto mb-6 bg-rose-500/10 border border-rose-500/20 text-rose-300 p-4 rounded-2xl text-sm relative">
          <span className="font-semibold">Analysis Failed:</span> {error}
          <button
            onClick={() => setError(null)}
            className="absolute top-4 right-4 text-xs hover:text-white"
          >
            Dismiss
          </button>
        </div>
      )}

      {activeView === "dashboard" && (
        <Dashboard onAnalyze={handleAnalyze} isLoading={isLoading} />
      )}

      {activeView === "results" && analysisData && (
        <Results
          data={analysisData}
          docUrl={docUrl}
          preferredLanguage={preferredLanguage}
          onProceedToCodeGen={handleProceedToCodeGen}
          onBack={() => setActiveView("dashboard")}
        />
      )}

      {activeView === "codegen" && analysisData && (
        <CodeGen
          selectedEndpointIds={selectedEndpointIds}
          initialLanguage={preferredLanguage}
          onBack={() => setActiveView("results")}
        />
      )}

      {activeView === "history" && (
        <History onSelectHistory={handleSelectHistory} />
      )}
    </Layout>
  );
}

export default App;
