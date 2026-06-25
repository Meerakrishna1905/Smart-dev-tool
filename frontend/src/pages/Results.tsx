import React, { useState, useEffect } from "react";
import { Shield, Sparkles, ArrowLeft, ArrowRight, Layers } from "lucide-react";
import type { AnalyzeResponse } from "../services/api";
import { EndpointCard } from "../components/EndpointCard";

interface ResultsProps {
  data: AnalyzeResponse;
  docUrl: string;
  preferredLanguage: string;
  onProceedToCodeGen: (selectedEndpointIds: number[]) => void;
  onBack: () => void;
}

export const Results: React.FC<ResultsProps> = ({
  data,
  docUrl,
  preferredLanguage,
  onProceedToCodeGen,
  onBack,
}) => {
  // Pre-select recommended endpoints returned by AI
  const recommendedIds = data.recommended_endpoints.map((ep) => ep.id);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);

  useEffect(() => {
    setSelectedIds(recommendedIds.length > 0 ? recommendedIds : data.endpoints.map(e => e.id));
  }, [data]);

  const toggleEndpoint = (id: number) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const selectAll = () => {
    setSelectedIds(data.endpoints.map((ep) => ep.id));
  };

  const selectNone = () => {
    setSelectedIds([]);
  };

  const handleProceed = () => {
    if (selectedIds.length === 0) return;
    onProceedToCodeGen(selectedIds);
  };

  return (
    <div className="space-y-8">
      {/* Header Info */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between border-b border-white/5 pb-6 gap-4">
        <div>
          <button
            onClick={onBack}
            className="flex items-center space-x-1 text-zinc-400 hover:text-white text-xs mb-3 transition duration-150"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Change URL or Use Case</span>
          </button>
          <h2 className="text-3xl font-extrabold text-white tracking-tight">{data.title}</h2>
          <span className="text-xs text-zinc-400 font-mono block mt-1 break-all">{docUrl}</span>
        </div>

        {/* Proceed Action Button */}
        <button
          onClick={handleProceed}
          disabled={selectedIds.length === 0}
          className="flex items-center justify-center space-x-2 bg-brand-600 hover:bg-brand-500 disabled:bg-zinc-800 disabled:text-zinc-500 text-white font-bold px-6 py-3.5 rounded-2xl transition shadow-lg shadow-brand-600/10 cursor-pointer disabled:cursor-not-allowed text-sm"
        >
          <span>Generate Client Wrapper</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>

      {/* Grid Layout for details */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Side: Auth & Recommendations */}
        <div className="space-y-8 lg:col-span-1">
          {/* Authentication Panel */}
          <div className="glass-panel rounded-3xl p-6 border-white/5 space-y-4">
            <div className="flex items-center space-x-2.5">
              <div className="p-2 bg-brand-600/20 rounded-xl flex items-center justify-center border border-brand-500/20">
                <Shield className="w-4 h-4 text-brand-400" />
              </div>
              <h3 className="font-bold text-white text-base">Authentication Method</h3>
            </div>
            <div className="bg-black/30 p-4 rounded-xl border border-white/5">
              <p className="text-sm text-zinc-300 font-mono leading-relaxed">{data.authentication}</p>
            </div>
          </div>

          {/* Strategy Recommendation Panel */}
          <div className="glass-panel rounded-3xl p-6 border-white/5 space-y-4">
            <div className="flex items-center space-x-2.5">
              <div className="p-2 bg-brand-600/20 rounded-xl flex items-center justify-center border border-brand-500/20">
                <Sparkles className="w-4 h-4 text-brand-400" />
              </div>
              <h3 className="font-bold text-white text-base">Integration Strategy</h3>
            </div>
            
            <p className="text-sm text-zinc-400 leading-relaxed">
              {data.strategy_recommendation}
            </p>

            {/* SDK Recommendations List */}
            {data.sdk_recommendations.length > 0 ? (
              <div className="space-y-3 pt-2">
                <h4 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Discovered SDKs</h4>
                {data.sdk_recommendations.map((sdk) => {
                  const isPref = sdk.sdk_language.toLowerCase() === preferredLanguage.toLowerCase();
                  return (
                    <div
                      key={sdk.id}
                      className={`p-3.5 rounded-xl border transition duration-150 ${
                        isPref
                          ? "bg-brand-600/10 border-brand-500/30"
                          : "bg-black/20 border-white/5"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-white truncate max-w-[150px]">{sdk.sdk_name}</span>
                        <span className="text-[10px] bg-white/5 px-2 py-0.5 rounded-md text-zinc-400 font-mono uppercase">
                          {sdk.sdk_language}
                        </span>
                      </div>
                      <code className="text-xs text-brand-300 font-mono block mt-2 bg-black/40 px-2.5 py-1.5 rounded-lg border border-white/5 overflow-x-auto">
                        {sdk.installation_command}
                      </code>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="p-3.5 bg-black/20 rounded-xl border border-white/5 text-xs text-zinc-500 italic">
                No official client SDKs were found documented. Fallback to generating a direct REST Wrapper client is recommended.
              </div>
            )}
          </div>
        </div>

        {/* Right Side: Endpoints List */}
        <div className="lg:col-span-2 space-y-6">
          <div className="flex items-center justify-between flex-wrap gap-4">
            <div className="flex items-center space-x-2">
              <Layers className="w-4 h-4 text-brand-400" />
              <h3 className="font-bold text-white text-lg">
                Available Endpoints
                <span className="text-xs font-normal text-zinc-500 ml-2">
                  ({selectedIds.length} of {data.endpoints.length} selected)
                </span>
              </h3>
            </div>
            
            <div className="flex space-x-2 text-xs">
              <button
                onClick={selectAll}
                className="bg-white/5 hover:bg-white/10 text-zinc-300 hover:text-white px-3 py-1.5 rounded-lg border border-white/5 transition"
              >
                Select All
              </button>
              <button
                onClick={selectNone}
                className="bg-white/5 hover:bg-white/10 text-zinc-300 hover:text-white px-3 py-1.5 rounded-lg border border-white/5 transition"
              >
                Clear Selection
              </button>
            </div>
          </div>

          {/* List display */}
          <div className="space-y-4 max-h-[600px] overflow-y-auto pr-1 scrollbar">
            {data.endpoints.map((ep) => {
              const isRec = recommendedIds.includes(ep.id);
              return (
                <EndpointCard
                  key={ep.id}
                  endpoint={ep}
                  isSelected={selectedIds.includes(ep.id)}
                  onToggleSelect={() => toggleEndpoint(ep.id)}
                  isRecommended={isRec}
                />
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
