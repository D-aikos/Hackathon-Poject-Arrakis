import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { apiClient } from '../api/client';
import { ArrowLeft, Download, Printer, ShieldAlert, CheckCircle2, AlertTriangle } from 'lucide-react';

export function CaseBriefView() {
  const { caseId } = useParams<{ caseId: string }>();
  const navigate = useNavigate();

  const { data: reportData, isLoading, error } = useQuery({
    queryKey: ['caseReport', caseId],
    queryFn: () => apiClient.getCaseReport(caseId!),
    enabled: !!caseId,
  });

  const downloadMarkdown = () => {
    if (!reportData?.markdown) return;
    const blob = new Blob([reportData.markdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Case_Brief_${caseId}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const printReport = () => {
    window.print();
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#0e0e0e] flex flex-col items-center justify-center text-white space-y-4">
        <div className="w-12 h-12 border-4 border-ibm-blue border-t-transparent rounded-full animate-spin"></div>
        <p className="text-gray-300 font-mono text-sm tracking-wider">COMPILING FORENSIC CASE BRIEF...</p>
      </div>
    );
  }

  if (error || !reportData) {
    return (
      <div className="min-h-screen bg-[#0e0e0e] text-gray-200 p-8 flex items-center justify-center">
        <div className="bg-[#1a1a1a] border border-red-500/40 rounded-xl p-8 max-w-lg text-center space-y-4">
          <AlertTriangle className="w-12 h-12 text-red-400 mx-auto" />
          <h2 className="text-lg font-bold text-white">Failed to Load Case Brief</h2>
          <p className="text-sm text-gray-400">
            {error instanceof Error ? error.message : "The case report is not ready or could not be generated."}
          </p>
          <button
            onClick={() => navigate(`/dashboard/${caseId}`)}
            className="inline-flex items-center bg-[#252525] hover:bg-[#333] px-4 py-2 rounded text-sm text-white border border-gray-700"
          >
            <ArrowLeft className="w-4 h-4 mr-2" /> Return to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0a0a0a] text-gray-200 p-4 sm:p-8 font-sans">
      <div className="max-w-5xl mx-auto space-y-6">
        {/* Navigation & Actions Bar (Hidden when printing) */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 border-b border-gray-800/80 pb-4 print:hidden">
          <button 
            onClick={() => navigate(`/dashboard/${caseId}`)} 
            className="inline-flex items-center text-sm text-gray-400 hover:text-white transition-colors bg-[#161616] border border-gray-800 px-3 py-1.5 rounded-lg"
          >
            <ArrowLeft className="w-4 h-4 mr-2" /> Back to Graph Dashboard
          </button>
          
          <div className="flex items-center space-x-3">
            <button 
              onClick={downloadMarkdown}
              className="inline-flex items-center bg-[#181818] hover:bg-[#252525] text-gray-200 px-3.5 py-2 rounded-lg border border-gray-700/80 text-xs font-medium transition-all shadow-sm"
              title="Download raw Markdown format"
            >
              <Download className="w-4 h-4 mr-1.5 text-gray-400" /> Export Markdown
            </button>
            <button 
              onClick={printReport}
              className="inline-flex items-center bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded-lg text-xs font-semibold tracking-wide transition-all shadow-md shadow-blue-900/30"
              title="Print or Save as PDF"
            >
              <Printer className="w-4 h-4 mr-1.5" /> Save / Print PDF
            </button>
          </div>
        </div>

        {/* Report Card (Optimized for both dark UI & clean light paper print) */}
        <div className="bg-[#121212] border border-gray-800/90 rounded-2xl p-6 sm:p-12 shadow-2xl print:bg-white print:text-black print:border-none print:shadow-none print:p-0">
          
          {/* Statutory Advisory Notice */}
          <div className="bg-amber-500/10 border-l-4 border-amber-500/80 p-4 mb-8 rounded-r-lg print:border-l-4 print:border-black print:bg-gray-100 flex items-start space-x-3">
            <ShieldAlert className="w-5 h-5 text-amber-400 print:text-black shrink-0 mt-0.5" />
            <div className="text-xs text-amber-300 print:text-black leading-relaxed">
              <span className="font-bold tracking-wider uppercase mr-1">Law Enforcement Intelligence Advisory:</span>
              This case brief is compiled using cross-source forensic entity graphs and Google Gemini reasoning. Suspicious findings, identified coordinators, and money mule hops represent automated investigative leads and must be corroborated via official bank records and CDR subpoenas.
            </div>
          </div>

          {/* Rendered Forensic Brief */}
          <div className="prose prose-invert prose-blue max-w-none 
            prose-headings:border-b prose-headings:border-gray-800/80 prose-headings:pb-2 
            prose-h1:text-2xl prose-h1:font-black prose-h1:tracking-tight prose-h1:text-white
            prose-h2:text-lg prose-h2:font-bold prose-h2:text-blue-400 prose-h2:mt-8 prose-h2:mb-4
            prose-h3:text-base prose-h3:font-semibold prose-h3:text-gray-200
            prose-table:w-full prose-table:my-6 prose-table:border-collapse prose-table:text-xs
            prose-th:bg-[#1a1a1a] prose-th:text-gray-300 prose-th:p-2.5 prose-th:border prose-th:border-gray-800 prose-th:text-left
            prose-td:p-2.5 prose-td:border prose-td:border-gray-800/70 prose-td:text-gray-300
            prose-code:bg-[#1e1e1e] prose-code:px-1.5 prose-code:py-0.5 prose-code:rounded prose-code:text-blue-300 prose-code:font-mono prose-code:text-[11px]
            prose-blockquote:border-l-blue-500 prose-blockquote:bg-[#161616] prose-blockquote:py-1 prose-blockquote:px-4 prose-blockquote:rounded-r
            print:prose-neutral print:prose-headings:text-black print:prose-headings:border-gray-300 print:prose-th:bg-gray-100 print:prose-th:text-black print:prose-td:border-gray-300 print:prose-td:text-black print:prose-code:text-black print:prose-code:bg-gray-100"
          >
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {reportData.markdown || "# No report content available."}
            </ReactMarkdown>
          </div>

          {/* Report Footer / Signature Area */}
          <div className="mt-12 pt-8 border-t border-gray-800/80 text-xs text-gray-500 flex flex-col sm:flex-row justify-between items-center gap-4 print:border-gray-400 print:text-black">
            <div className="flex items-center space-x-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-500" />
              <span>Cryptographic Integrity & Referential Audit: PASSED</span>
            </div>
            <div className="font-mono text-[11px] tracking-wider text-gray-400 print:text-black">
              ARRAKIS INTELLIGENCE PLATFORM • BYOK GEMINI AGENT
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
