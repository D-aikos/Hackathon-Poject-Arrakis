import React, { useState } from 'react';
import { Upload, FolderGit2, Play, FileCheck, X, Activity } from 'lucide-react';

interface UploadedFile {
  id: string;
  name: string;
  size: string;
  type: string;
  recordCount: number;
}

export function CaseIntake() {
  const [caseName, setCaseName] = useState('');
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const [isStarting, setIsStarting] = useState(false);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    
    // Mock processing files
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const newFiles: UploadedFile[] = Array.from(e.dataTransfer.files).map((f, i) => ({
        id: Math.random().toString(36).substr(2, 9),
        name: f.name,
        size: (f.size / 1024).toFixed(1) + ' KB',
        type: ['TRANSACTION', 'CALL', 'SIM', 'DEVICE', 'PERSON', 'IP'][Math.floor(Math.random() * 6)],
        recordCount: Math.floor(Math.random() * 500) + 10,
      }));
      setFiles(prev => [...prev, ...newFiles]);
    }
  };

  const removeFile = (id: string) => {
    setFiles(prev => prev.filter(f => f.id !== id));
  };

  const startInvestigation = () => {
    if (!caseName || files.length === 0) return;
    setIsStarting(true);
    // Here we would typically hit the /api/cases and /api/cases/{id}/investigate endpoints
    setTimeout(() => {
      setIsStarting(false);
      alert('Investigation Started! (Mock)');
    }, 2000);
  };

  return (
    <div className="min-h-screen bg-[#0d1117] text-white flex flex-col items-center py-16 px-4 sm:px-6 lg:px-8 font-sans selection:bg-indigo-500/30">
      
      {/* Background gradients */}
      <div className="fixed inset-0 z-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-[40%] -left-[20%] w-[70%] h-[70%] rounded-full bg-indigo-900/20 blur-[120px]" />
        <div className="absolute top-[60%] -right-[20%] w-[60%] h-[60%] rounded-full bg-blue-900/20 blur-[100px]" />
      </div>

      <div className="relative z-10 w-full max-w-4xl space-y-10">
        
        {/* Header */}
        <div className="text-center space-y-4">
          <div className="inline-flex items-center justify-center p-3 rounded-2xl bg-indigo-500/10 mb-2 border border-indigo-500/20 shadow-[0_0_30px_rgba(99,102,241,0.15)]">
            <FolderGit2 className="w-8 h-8 text-indigo-400" />
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-white via-indigo-100 to-indigo-300">
            New Investigation
          </h1>
          <p className="text-gray-400 text-lg max-w-2xl mx-auto">
            Upload structured evidence logs to build the relationship graph and initiate IBM Bob's pattern analysis.
          </p>
        </div>

        {/* Main Card */}
        <div className="backdrop-blur-xl bg-white/[0.02] border border-white/10 p-8 rounded-3xl shadow-2xl space-y-8 relative overflow-hidden transition-all duration-300 hover:border-white/15">
          
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-indigo-500 via-blue-500 to-indigo-500 opacity-50" />

          {/* Case Name Input */}
          <div className="space-y-3">
            <label htmlFor="case-name" className="block text-sm font-medium text-gray-300 tracking-wide uppercase">
              Case Name
            </label>
            <input
              id="case-name"
              type="text"
              value={caseName}
              onChange={(e) => setCaseName(e.target.value)}
              placeholder="e.g. Jamtara SIM Swap Network"
              className="w-full bg-black/40 border border-white/10 rounded-xl px-5 py-4 text-white placeholder-gray-600 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 focus:border-indigo-500/50 transition-all text-lg shadow-inner"
            />
          </div>

          {/* File Upload Area */}
          <div className="space-y-3">
            <label className="block text-sm font-medium text-gray-300 tracking-wide uppercase">
              Evidence Files (CSV)
            </label>
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={`relative group border-2 border-dashed rounded-2xl px-6 py-12 text-center transition-all duration-300 ${
                isDragging 
                  ? 'border-indigo-500 bg-indigo-500/10' 
                  : 'border-white/10 bg-black/20 hover:border-white/20 hover:bg-black/30'
              }`}
            >
              <input type="file" multiple accept=".csv" className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" onChange={(e) => {
                  if (e.target.files) {
                     // Trigger same mock parsing as drop
                     const mockDrop = { preventDefault: () => {}, dataTransfer: { files: e.target.files } } as unknown as React.DragEvent;
                     handleDrop(mockDrop);
                  }
              }} />
              <div className="flex flex-col items-center space-y-4">
                <div className={`p-4 rounded-full transition-colors duration-300 ${isDragging ? 'bg-indigo-500/20 text-indigo-400' : 'bg-white/5 text-gray-400 group-hover:text-indigo-400 group-hover:bg-indigo-500/10'}`}>
                  <Upload className="w-8 h-8" />
                </div>
                <div>
                  <p className="text-lg font-medium text-gray-200">
                    Drag and drop CSV files here
                  </p>
                  <p className="text-sm text-gray-500 mt-1">
                    Transactions, Calls, SIM logs, Devices, IPs, or Locations
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Uploaded Files List */}
          {files.length > 0 && (
            <div className="space-y-4 animate-in fade-in slide-in-from-bottom-4 duration-500">
              <h3 className="text-sm font-medium text-gray-300 uppercase tracking-wide flex items-center">
                Detected Evidence <span className="ml-2 px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 text-xs">{files.length}</span>
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {files.map(file => (
                  <div key={file.id} className="flex items-center justify-between p-4 rounded-xl bg-white/5 border border-white/5 hover:bg-white/10 transition-colors group">
                    <div className="flex items-center space-x-4">
                      <div className="p-2 rounded-lg bg-indigo-500/20">
                        <FileCheck className="w-5 h-5 text-indigo-400" />
                      </div>
                      <div>
                        <p className="text-sm font-medium text-gray-200 truncate max-w-[150px] sm:max-w-[200px]">{file.name}</p>
                        <div className="flex items-center space-x-2 mt-1">
                          <span className="text-[10px] uppercase font-bold tracking-wider text-blue-400">{file.type}</span>
                          <span className="text-gray-600 text-xs">•</span>
                          <span className="text-gray-400 text-xs">{file.recordCount} records</span>
                        </div>
                      </div>
                    </div>
                    <button 
                      onClick={() => removeFile(file.id)}
                      className="p-2 rounded-lg text-gray-500 hover:text-red-400 hover:bg-red-400/10 opacity-0 group-hover:opacity-100 transition-all"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Action Footer */}
          <div className="pt-6 mt-6 border-t border-white/10 flex justify-end">
            <button
              disabled={!caseName || files.length === 0 || isStarting}
              onClick={startInvestigation}
              className={`relative overflow-hidden inline-flex items-center px-8 py-4 rounded-xl font-semibold text-lg transition-all duration-300 ${
                !caseName || files.length === 0
                  ? 'bg-white/5 text-gray-500 cursor-not-allowed'
                  : 'bg-indigo-600 hover:bg-indigo-500 text-white shadow-[0_0_20px_rgba(79,70,229,0.4)] hover:shadow-[0_0_30px_rgba(79,70,229,0.6)] hover:-translate-y-0.5'
              }`}
            >
              <span className={`flex items-center ${isStarting ? 'opacity-0' : 'opacity-100'}`}>
                Start Investigation
                <Play className="w-5 h-5 ml-2 fill-current" />
              </span>
              
              {isStarting && (
                <div className="absolute inset-0 flex items-center justify-center">
                  <Activity className="w-6 h-6 animate-pulse" />
                  <span className="ml-2 animate-pulse">Initializing...</span>
                </div>
              )}
            </button>
          </div>
          
        </div>
      </div>
    </div>
  );
}
