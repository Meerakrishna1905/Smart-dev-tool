import React, { useState } from "react";
import { Link2, FileText, Send, Sparkles } from "lucide-react";

interface DashboardProps {
  onAnalyze: (url: string, useCase: string, preferredLanguage: string) => void;
  isLoading: boolean;
}

export const Dashboard: React.FC<DashboardProps> = ({ onAnalyze, isLoading }) => {
  const [url, setUrl] = useState("");
  const [useCase, setUseCase] = useState("");
  const [language, setLanguage] = useState("python");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!url || !useCase) return;
    onAnalyze(url, useCase, language);
  };

  const languages = [
    { id: "python", name: "Python" },
    { id: "typescript", name: "TypeScript" },
    { id: "javascript", name: "JavaScript" },
    { id: "go", name: "Go" },
    { id: "java", name: "Java" },
  ];

  return (
    <div className="space-y-8 max-w-4xl mx-auto py-4">
      {/* Intro hero text */}
      <div className="text-center space-y-3">
        <div className="inline-flex items-center space-x-2 bg-brand-600/10 border border-brand-500/20 px-3.5 py-1.5 rounded-full text-xs font-semibold text-brand-300">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Intelligent Integration Assistant</span>
        </div>
        <h2 className="text-4xl font-extrabold text-white tracking-tight">
          Smart DevTool for <span className="bg-gradient-to-r from-brand-400 to-violet-400 bg-clip-text text-transparent">API Integration</span>
        </h2>
        <p className="text-gray-400 max-w-xl mx-auto text-sm leading-relaxed">
          Paste any API documentation URL and describe your target use case. The AI agent will scrape, analyze the endpoints, recommend strategies, and generate type-safe clients.
        </p>
      </div>

      {/* Main Form Panel */}
      <div className="glass-panel rounded-3xl p-8 border-white/5 relative overflow-hidden">
        {/* Subtle glowing orb */}
        <div className="absolute top-0 right-0 w-64 h-64 bg-brand-600/5 rounded-full blur-3xl -z-10"></div>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Documentation URL */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-300 flex items-center space-x-2">
              <Link2 className="w-4 h-4 text-brand-400" />
              <span>API Documentation URL</span>
            </label>
            <input
              type="url"
              required
              placeholder="https://api.stripe.com/docs or https://docs.github.com"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              disabled={isLoading}
              className="w-full glass-input px-4 py-3.5 rounded-2xl text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
            />
          </div>

          {/* Intended Use Case */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-gray-300 flex items-center space-x-2">
              <FileText className="w-4 h-4 text-brand-400" />
              <span>Intended Use Case</span>
            </label>
            <textarea
              required
              rows={4}
              placeholder="e.g. I want to build a user onboarding flow where I register a new customer, assign them to a premium plan subscription, and send an email confirmation."
              value={useCase}
              onChange={(e) => setUseCase(e.target.value)}
              disabled={isLoading}
              className="w-full glass-input px-4 py-3.5 rounded-2xl text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-brand-500 resize-none"
            />
          </div>

          {/* Preferred Programming Language */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-center">
            <div className="space-y-2">
              <label className="text-sm font-semibold text-gray-300">Preferred Programming Language</label>
              <div className="grid grid-cols-5 gap-2 bg-black/45 p-1 rounded-2xl border border-white/5">
                {languages.map((lang) => (
                  <button
                    key={lang.id}
                    type="button"
                    onClick={() => setLanguage(lang.id)}
                    disabled={isLoading}
                    className={`py-2 px-1 text-xs rounded-xl font-medium transition-all duration-150 ${
                      language === lang.id
                        ? "bg-brand-600 text-white shadow-md shadow-brand-600/10 border border-brand-500/20"
                        : "text-gray-400 hover:text-white"
                    }`}
                  >
                    {lang.name}
                  </button>
                ))}
              </div>
            </div>

            {/* Submit Action */}
            <div className="pt-8">
              <button
                type="submit"
                disabled={isLoading || !url || !useCase}
                className="w-full bg-brand-600 hover:bg-brand-500 disabled:bg-zinc-800 disabled:text-zinc-500 text-white py-3.5 px-6 rounded-2xl font-bold flex items-center justify-center space-x-2 transition shadow-lg shadow-brand-600/10 cursor-pointer disabled:cursor-not-allowed text-sm"
              >
                {isLoading ? (
                  <>
                    <svg className="animate-spin h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    <span>Scraping & Analyzing Documentation...</span>
                  </>
                ) : (
                  <>
                    <Send className="w-4 h-4" />
                    <span>Analyze API Documentation</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};
