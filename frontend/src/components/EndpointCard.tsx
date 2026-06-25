import React, { useState } from "react";
import { ChevronDown, ChevronUp, Database, RefreshCw } from "lucide-react";
import type { Endpoint } from "../services/api";

interface EndpointCardProps {
  endpoint: Endpoint;
  isSelected: boolean;
  onToggleSelect: () => void;
  isRecommended?: boolean;
}

export const EndpointCard: React.FC<EndpointCardProps> = ({
  endpoint,
  isSelected,
  onToggleSelect,
  isRecommended = false,
}) => {
  const [isOpen, setIsOpen] = useState(false);

  const getMethodBadgeClass = (method: string) => {
    switch (method.toUpperCase()) {
      case "GET":
        return "bg-emerald-500/10 text-emerald-400 border-emerald-500/20";
      case "POST":
        return "bg-sky-500/10 text-sky-400 border-sky-500/20";
      case "PUT":
      case "PATCH":
        return "bg-amber-500/10 text-amber-400 border-amber-500/20";
      case "DELETE":
        return "bg-rose-500/10 text-rose-400 border-rose-500/20";
      default:
        return "bg-gray-500/10 text-gray-400 border-gray-500/20";
    }
  };

  return (
    <div className={`glass-panel rounded-2xl overflow-hidden transition-all duration-300 ${isSelected ? "border-brand-500/40 ring-1 ring-brand-500/20" : "border-white/5"}`}>
      {/* Top Header Row */}
      <div className="p-4 flex items-center justify-between hover:bg-white/[0.02] cursor-pointer duration-150" onClick={() => setIsOpen(!isOpen)}>
        <div className="flex items-center space-x-4 flex-1">
          {/* Checkbox */}
          <input
            type="checkbox"
            checked={isSelected}
            onChange={(e) => {
              e.stopPropagation();
              onToggleSelect();
            }}
            className="w-4 h-4 rounded text-brand-600 focus:ring-brand-500/30 border-white/10 bg-dark-900 cursor-pointer"
          />

          {/* HTTP Method Badge */}
          <span className={`px-2.5 py-1 text-xs font-mono font-bold uppercase rounded-lg border ${getMethodBadgeClass(endpoint.method)}`}>
            {endpoint.method}
          </span>

          {/* Endpoint Path */}
          <span className="font-mono text-sm text-gray-200 truncate">{endpoint.path}</span>
          
          {/* Recommended Badge */}
          {isRecommended && (
            <span className="px-2 py-0.5 text-[10px] bg-brand-600/20 text-brand-300 font-semibold tracking-wide rounded-full border border-brand-500/30">
              Recommended
            </span>
          )}
        </div>

        <div className="flex items-center space-x-3">
          <span className="text-xs text-gray-400 hidden sm:inline truncate max-w-xs">{endpoint.description}</span>
          <button className="text-gray-400 hover:text-white transition-colors">
            {isOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* Expanded Details Pane */}
      {isOpen && (
        <div className="p-5 border-t border-white/5 bg-dark-950/40 space-y-4">
          {endpoint.description && (
            <div>
              <h4 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-1">Description</h4>
              <p className="text-sm text-gray-300">{endpoint.description}</p>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Request Schema */}
            <div>
              <div className="flex items-center space-x-1.5 mb-2">
                <Database className="w-3.5 h-3.5 text-brand-400" />
                <h4 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Request Schema</h4>
              </div>
              {endpoint.request_schema ? (
                <pre className="text-xs font-mono text-gray-300 bg-black/40 p-3 rounded-xl border border-white/5 overflow-x-auto max-h-48 scrollbar">
                  {JSON.stringify(endpoint.request_schema, null, 2)}
                </pre>
              ) : (
                <div className="text-xs text-gray-500 italic bg-black/20 p-3 rounded-xl border border-white/5">
                  No request body/parameters required.
                </div>
              )}
            </div>

            {/* Response Schema */}
            <div>
              <div className="flex items-center space-x-1.5 mb-2">
                <RefreshCw className="w-3.5 h-3.5 text-emerald-400" />
                <h4 className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Response Schema</h4>
              </div>
              {endpoint.response_schema ? (
                <pre className="text-xs font-mono text-gray-300 bg-black/40 p-3 rounded-xl border border-white/5 overflow-x-auto max-h-48 scrollbar">
                  {JSON.stringify(endpoint.response_schema, null, 2)}
                </pre>
              ) : (
                <div className="text-xs text-gray-500 italic bg-black/20 p-3 rounded-xl border border-white/5">
                  No response schema documented.
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
