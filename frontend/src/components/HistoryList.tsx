import React from "react";
import { Calendar, ArrowRight, ExternalLink, Hash } from "lucide-react";
import type { HistoryItem } from "../services/api";

interface HistoryListProps {
  history: HistoryItem[];
  onSelect: (item: HistoryItem) => void;
}

export const HistoryList: React.FC<HistoryListProps> = ({ history, onSelect }) => {
  if (history.length === 0) {
    return (
      <div className="glass-panel rounded-2xl p-12 text-center border-white/5 flex flex-col items-center justify-center">
        <div className="bg-brand-600/10 p-4 rounded-full border border-brand-500/20 mb-4">
          <Hash className="w-8 h-8 text-brand-400" />
        </div>
        <h3 className="text-lg font-semibold text-white mb-1">No history yet</h3>
        <p className="text-sm text-gray-400 max-w-sm">
          Submit your first API documentation URL in the analyze page to view parsed history here.
        </p>
      </div>
    );
  }

  const formatDate = (dateStr: string) => {
    try {
      const date = new Date(dateStr);
      return date.toLocaleDateString(undefined, {
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });
    } catch {
      return dateStr;
    }
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {history.map((item) => (
        <div
          key={item.id}
          className="glass-panel glass-panel-hover rounded-2xl p-6 flex flex-col justify-between border-white/5 cursor-pointer relative overflow-hidden group"
          onClick={() => onSelect(item)}
        >
          {/* Subtle gradient flash */}
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-brand-500 to-violet-500 opacity-50 group-hover:opacity-100 transition-opacity"></div>
          
          <div>
            {/* Title & URL */}
            <h3 className="font-bold text-white text-base group-hover:text-brand-300 transition-colors truncate">
              {item.title}
            </h3>
            
            <a
              href={item.url}
              target="_blank"
              rel="noopener noreferrer"
              onClick={(e) => e.stopPropagation()}
              className="text-xs text-gray-400 hover:text-brand-400 flex items-center space-x-1 mt-1 font-mono truncate"
            >
              <span className="truncate max-w-[200px]">{item.url}</span>
              <ExternalLink className="w-3 h-3 flex-shrink-0" />
            </a>

            {/* Endpoints Count Badge */}
            <div className="mt-4 flex items-center space-x-2 text-xs bg-white/5 w-fit px-3 py-1.5 rounded-xl border border-white/5">
              <span className="font-semibold text-brand-400">{item.endpoints_count}</span>
              <span className="text-gray-400">Endpoints Extracted</span>
            </div>
          </div>

          <div className="border-t border-white/5 mt-6 pt-4 flex items-center justify-between text-[11px] text-gray-500">
            <div className="flex items-center space-x-1">
              <Calendar className="w-3 h-3 text-gray-400" />
              <span>{formatDate(item.created_at)}</span>
            </div>
            
            <div className="flex items-center space-x-1.5 text-brand-400 group-hover:translate-x-1.5 transition-transform duration-200 font-semibold">
              <span>View Details</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};
