import React from "react";
import { Terminal, History, Sparkles, Layers, Cpu } from "lucide-react";

interface LayoutProps {
  children: React.ReactNode;
  activeView: string;
  setActiveView: (view: string) => void;
}

export const Layout: React.FC<LayoutProps> = ({
  children,
  activeView,
  setActiveView,
}) => {
  const menuItems = [
    { id: "dashboard", label: "Analyze API", icon: Sparkles },
    { id: "history", label: "History", icon: History },
  ];

  return (
    <div className="flex min-h-screen bg-dark-950 text-gray-100 selection:bg-brand-500/30 selection:text-brand-200">
      {/* Sidebar */}
      <aside className="w-64 border-r border-white/5 bg-dark-900/60 backdrop-blur-xl flex flex-col justify-between fixed h-full z-30">
        <div>
          {/* Logo Header */}
          <div className="p-6 border-b border-white/5 flex items-center space-x-3">
            <div className="bg-brand-600 p-2 rounded-xl shadow-lg shadow-brand-500/20 flex items-center justify-center">
              <Terminal className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="font-bold text-lg leading-none text-white tracking-tight">SmartDev</h1>
              <span className="text-[10px] text-brand-400 font-semibold tracking-wider uppercase">API Tool</span>
            </div>
          </div>

          {/* Navigation Menu */}
          <nav className="p-4 space-y-2 mt-4">
            {menuItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeView === item.id || (item.id === "dashboard" && (activeView === "results" || activeView === "codegen"));
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveView(item.id)}
                  className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl transition-all duration-200 group text-sm font-medium ${
                    isActive
                      ? "bg-brand-600/15 text-brand-300 border border-brand-500/25 shadow-md shadow-brand-500/5"
                      : "text-gray-400 hover:text-white hover:bg-white/5 border border-transparent"
                  }`}
                >
                  <Icon className={`w-4 h-4 transition-transform group-hover:scale-110 duration-200 ${isActive ? "text-brand-400" : "text-gray-400"}`} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Footer info */}
        <div className="p-6 border-t border-white/5 text-center text-xs text-gray-500 flex flex-col items-center space-y-2">
          <div className="flex items-center space-x-1.5 bg-white/5 px-2.5 py-1 rounded-full text-[10px] text-gray-400 font-mono">
            <Cpu className="w-3 h-3 text-brand-400 animate-pulse" />
            <span>AI ENGINE ACTIVE</span>
          </div>
          <span>Smart DevTool v1.0</span>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 pl-64 flex flex-col min-h-screen">
        {/* Top bar header */}
        <header className="h-16 border-b border-white/5 bg-dark-950/20 backdrop-blur-md flex items-center justify-between px-8 sticky top-0 z-20">
          <div className="flex items-center space-x-2">
            <Layers className="w-4 h-4 text-brand-400" />
            <span className="text-sm font-semibold tracking-wide text-white uppercase">
              {activeView === "dashboard" && "Documentation Analyzer"}
              {activeView === "results" && "Analysis Results"}
              {activeView === "codegen" && "Wrapper Code Generator"}
              {activeView === "history" && "Analysis Archives"}
            </span>
          </div>

          <div className="text-xs text-gray-400 flex items-center space-x-2">
            <span className="inline-block w-2.5 h-2.5 bg-emerald-500 rounded-full animate-pulse"></span>
            <span>API Server Online</span>
          </div>
        </header>

        {/* Main Content Page */}
        <main className="flex-1 p-8 max-w-7xl mx-auto w-full">
          {children}
        </main>
      </div>
    </div>
  );
};
