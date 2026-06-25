import React, { useState } from "react";
import { Copy, Check, Download, FileCode } from "lucide-react";

interface CodeViewerProps {
  code: string;
  language: string;
}

export const CodeViewer: React.FC<CodeViewerProps> = ({ code, language }) => {
  const [copied, setCopied] = useState(false);

  const getFileExtension = (lang: string) => {
    switch (lang.toLowerCase()) {
      case "python":
        return "py";
      case "java":
        return "java";
      case "javascript":
        return "js";
      case "typescript":
        return "ts";
      case "go":
        return "go";
      default:
        return "txt";
    }
  };

  const getFileName = (lang: string) => {
    const ext = getFileExtension(lang);
    return `api_client.${ext}`;
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error("Failed to copy text: ", err);
    }
  };

  const handleDownload = () => {
    const filename = getFileName(language);
    const blob = new Blob([code], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  // Split code into lines for line number display
  const codeLines = code.split("\n");

  return (
    <div className="glass-panel rounded-2xl overflow-hidden flex flex-col h-full border-white/5">
      {/* Top Header Controls Bar */}
      <div className="bg-dark-900/80 px-6 py-4 flex items-center justify-between border-b border-white/5">
        <div className="flex items-center space-x-2.5">
          <div className="p-1.5 bg-brand-600/20 rounded-lg flex items-center justify-center border border-brand-500/20">
            <FileCode className="w-4 h-4 text-brand-400" />
          </div>
          <div>
            <span className="text-sm font-semibold text-white">{getFileName(language)}</span>
            <span className="text-[10px] text-gray-400 block font-mono capitalize">{language} Client</span>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          {/* Copy Button */}
          <button
            onClick={handleCopy}
            className="flex items-center space-x-1.5 bg-white/5 hover:bg-white/10 text-xs px-3.5 py-2 rounded-xl text-gray-300 hover:text-white transition duration-150 border border-white/5"
            title="Copy Code to Clipboard"
          >
            {copied ? (
              <>
                <Check className="w-3.5 h-3.5 text-emerald-400" />
                <span className="text-emerald-400 font-medium">Copied!</span>
              </>
            ) : (
              <>
                <Copy className="w-3.5 h-3.5" />
                <span>Copy</span>
              </>
            )}
          </button>

          {/* Download Button */}
          <button
            onClick={handleDownload}
            className="flex items-center space-x-1.5 bg-brand-600 hover:bg-brand-500 text-xs px-3.5 py-2 rounded-xl text-white font-medium shadow-lg shadow-brand-600/10 transition duration-150"
            title="Download Code File"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download</span>
          </button>
        </div>
      </div>

      {/* Editor Content Box */}
      <div className="flex-1 bg-black/35 font-mono text-sm overflow-auto p-4 flex min-h-[500px]">
        {/* Line Numbers column */}
        <div className="select-none text-right text-gray-600 pr-4 border-r border-white/5 select-none font-mono text-xs text-zinc-600 w-10 flex flex-col justify-start">
          {codeLines.map((_, i) => (
            <div key={i} className="leading-6">
              {i + 1}
            </div>
          ))}
        </div>

        {/* Code Content column */}
        <pre className="pl-4 text-gray-200 overflow-x-auto flex-1 leading-6 font-mono text-xs w-full text-zinc-200">
          <code>
            {codeLines.map((line, i) => (
              <div key={i} className="min-h-[24px]">
                {line || " "}
              </div>
            ))}
          </code>
        </pre>
      </div>
    </div>
  );
};
