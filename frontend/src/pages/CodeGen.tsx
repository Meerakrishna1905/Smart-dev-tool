import React, { useState, useEffect } from "react";
import { ArrowLeft, RefreshCw, Settings, CheckCircle } from "lucide-react";
import { apiService } from "../services/api";
import { CodeViewer } from "../components/CodeViewer";

interface CodeGenProps {
  selectedEndpointIds: number[];
  initialLanguage: string;
  onBack: () => void;
}

export const CodeGen: React.FC<CodeGenProps> = ({
  selectedEndpointIds,
  initialLanguage,
  onBack,
}) => {
  const [language, setLanguage] = useState(initialLanguage);
  const [code, setCode] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const languages = [
    { id: "python", name: "Python" },
    { id: "typescript", name: "TypeScript" },
    { id: "javascript", name: "JavaScript" },
    { id: "go", name: "Go" },
    { id: "java", name: "Java" },
  ];

  const generateCode = async (targetLang: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await apiService.generateWrapper({
        language: targetLang,
        endpoint_ids: selectedEndpointIds,
      });
      setCode(response.generated_code);
    } catch (err: any) {
      console.error(err);
      setError(
        err.response?.data?.detail || "An error occurred while generating the wrapper code."
      );
    } finally {
      setIsLoading(false);
    }
  };

  // Automatically trigger code generation on mount
  useEffect(() => {
    generateCode(language);
  }, [selectedEndpointIds]);

  const handleLanguageChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const targetLang = e.target.value;
    setLanguage(targetLang);
    generateCode(targetLang);
  };

  return (
    <div className="space-y-8">
      {/* Header controls bar */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between border-b border-white/5 pb-6 gap-4">
        <div>
          <button
            onClick={onBack}
            className="flex items-center space-x-1 text-zinc-400 hover:text-white text-xs mb-3 transition duration-150"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Endpoints list</span>
          </button>
          <h2 className="text-3xl font-extrabold text-white tracking-tight">Generated Integration Client</h2>
          <span className="text-xs text-zinc-400 block mt-1">
            Generated client wrapper including {selectedEndpointIds.length} selected endpoints.
          </span>
        </div>

        {/* Language selector controls */}
        <div className="flex items-center space-x-3">
          <label className="text-xs text-zinc-400 font-medium whitespace-nowrap">Target Language:</label>
          <select
            value={language}
            onChange={handleLanguageChange}
            disabled={isLoading}
            className="bg-dark-900 border border-white/10 rounded-xl px-4 py-2 text-sm text-white focus:outline-none focus:border-brand-500 disabled:opacity-50 cursor-pointer"
          >
            {languages.map((lang) => (
              <option key={lang.id} value={lang.id}>
                {lang.name}
              </option>
            ))}
          </select>

          <button
            onClick={() => generateCode(language)}
            disabled={isLoading}
            className="p-2.5 bg-white/5 hover:bg-white/10 text-zinc-300 hover:text-white border border-white/5 rounded-xl transition duration-150 disabled:opacity-50 cursor-pointer"
            title="Regenerate Wrapper Code"
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? "animate-spin" : ""}`} />
          </button>
        </div>
      </div>

      {/* Main Content Area */}
      {error && (
        <div className="bg-rose-500/10 border border-rose-500/20 text-rose-300 p-4 rounded-2xl text-sm">
          <strong>Error:</strong> {error}
        </div>
      )}

      <div className="relative">
        {/* Loading overlay panel */}
        {isLoading && (
          <div className="absolute inset-0 bg-dark-950/70 backdrop-blur-sm z-10 flex flex-col items-center justify-center rounded-2xl space-y-4 min-h-[500px]">
            <div className="relative">
              {/* Spinning brand glow */}
              <div className="w-12 h-12 rounded-full border-4 border-brand-500/25 border-t-brand-500 animate-spin"></div>
              <Settings className="w-6 h-6 text-brand-400 absolute inset-0 m-auto animate-pulse" />
            </div>
            <div className="text-center">
              <h3 className="font-semibold text-white">Generating client wrapper...</h3>
              <p className="text-xs text-zinc-400 mt-1 max-w-xs px-4">
                The AI model is creating a type-safe client class in {language.toUpperCase()} incorporating your chosen endpoints.
              </p>
            </div>
          </div>
        )}

        {/* Code Viewer Panel */}
        {!isLoading && code && (
          <div className="transition-all duration-300 ease-in-out">
            <CodeViewer code={code} language={language} />
            
            <div className="mt-4 flex items-center space-x-2 text-xs text-zinc-400 bg-white/[0.02] p-4 rounded-xl border border-white/5">
              <CheckCircle className="w-4 h-4 text-emerald-500 flex-shrink-0" />
              <span>
                Wrapper client fully optimized. It incorporates automatic request handling, base-class connection definitions, typing interfaces, exception declarations, and standard mock examples.
              </span>
            </div>
          </div>
        )}

        {/* Empty placeholder panel */}
        {!isLoading && !code && !error && (
          <div className="glass-panel rounded-2xl p-12 text-center text-zinc-500 italic border-white/5">
            Click the regenerate button to trigger client wrapper generation.
          </div>
        )}
      </div>
    </div>
  );
};
