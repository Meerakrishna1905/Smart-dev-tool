import React, { useState, useEffect } from "react";
import { HistoryList } from "../components/HistoryList";
import { apiService } from "../services/api";
import type { HistoryItem } from "../services/api";
import { RefreshCw } from "lucide-react";

interface HistoryProps {
  onSelectHistory: (item: HistoryItem) => void;
}

export const History: React.FC<HistoryProps> = ({ onSelectHistory }) => {
  const [historyList, setHistoryList] = useState<HistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchHistory = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await apiService.getHistory();
      setHistoryList(data);
    } catch (err: any) {
      console.error(err);
      setError("Failed to retrieve documentation history from server.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  return (
    <div className="space-y-6">
      {/* Header Row */}
      <div className="flex items-center justify-between border-b border-white/5 pb-4">
        <div>
          <h2 className="text-3xl font-extrabold text-white tracking-tight font-sans">Analysis History</h2>
          <p className="text-xs text-zinc-400 block mt-1">
            Browse through previously scraped API documentations, endpoints, and strategies.
          </p>
        </div>

        <button
          onClick={fetchHistory}
          disabled={isLoading}
          className="flex items-center space-x-1.5 bg-white/5 hover:bg-white/10 text-xs px-3 py-2 rounded-xl text-zinc-300 hover:text-white transition duration-150 border border-white/5 disabled:opacity-50 cursor-pointer"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
          <span>Refresh</span>
        </button>
      </div>

      {error && (
        <div className="bg-rose-500/10 border border-rose-500/20 text-rose-300 p-4 rounded-xl text-sm">
          {error}
        </div>
      )}

      {isLoading ? (
        <div className="flex flex-col items-center justify-center py-20 space-y-3">
          <div className="w-10 h-10 border-4 border-brand-500/20 border-t-brand-500 rounded-full animate-spin"></div>
          <span className="text-sm text-zinc-400">Loading history logs...</span>
        </div>
      ) : (
        <HistoryList history={historyList} onSelect={onSelectHistory} />
      )}
    </div>
  );
};
