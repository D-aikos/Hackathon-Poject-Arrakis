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
      const newFiles: UploadedFile[] = Array.from(e.dataTransfer.files).map((f) => ({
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
    setTimeout(() => {
      setIsStarting(false);
      alert('Investigation Started! (Mock)');
    }, 2000);
  };

  return (
    <div className="min-h-screen bg-ibm-dark text-white flex flex-col items-center py-12 px-4 sm:px-6 lg:px-8 font-sans w-full">
      
      {/* Background accents (IBM Blue glow) */}
      <div className="fixed inset-0 z-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-[20%] -left-[10%] w-[50%] h-[50%] rounded-full bg-ibm-blue/10 blur-[120px]" />
      </div>

      <div className="relative z-10 w-full max-w-5xl flex flex-col items-center">
        
        {/* Header - IBM / BOB Branding */}
        <div className="w-full flex items-center justify-between mb-16">
          <div className="flex items-center space-x-3">
             <div className="w-10 h-10 bg-bob-orange flex items-center justify-center rounded shadow-lg shadow-bob-orange/20">
                <span className="font-bold text-xl tracking-tighter">B</span>
             </div>
             <div className="h-6 w-px bg-gray-700 mx-2"></div>
             <div className="flex space-x-1">
                <span className="text-2xl font-bold tracking-tight text-white">Fraud</span>
                <span className="text-2xl font-light tracking-tight text-ibm-blue">Graph</span>
             </div>
          </div>
          <div className="text-sm text-gray-400 border border-gray-700 rounded-full px-4 py-1 bg-ibm-gray/50 backdrop-blur">
            Powered by IBM Bob
          </div>
        </div>

        {/* Main Title Area */}
        <div className="w-full mb-10">
          <h1 className="text-4xl md:text-5xl font-light tracking-tight text-white mb-3">
            Initialize <span className="font-semibold">Investigation</span>
          </h1>
          <p className="text-gray-400 text-lg max-w-2xl">
            Upload structured evidence logs to build the relationship graph and initiate the Bob Analysis Agent.
          </p>
        </div>

        {/* Main Card (IBM Carbon Style: sharp corners, solid gray) */}
        <div className="w-full bg-ibm-gray border border-gray-700 shadow-2xl p-8 md:p-10">
          
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
            {/* Left Column: Form & Upload */}
            <div className="space-y-8">
              
              {/* Case Name Input */}
              <div className="space-y-3">
                <label htmlFor="case-name" className="block text-sm font-medium text-gray-300">
                  Case Name
                </label>
                <input
                  id="case-name"
                  type="text"
                  value={caseName}
                  onChange={(e) => setCaseName(e.target.value)}
                  placeholder="e.g. Jamtara SIM Swap Network"
                  className="w-full bg-ibm-dark border-b-2 border-transparent hover:border-gray-500 focus:border-ibm-blue px-4 py-4 text-white placeholder-gray-500 focus:outline-none transition-colors text-lg"
                />
              </div>

              {/* File Upload Area */}
              <div className="space-y-3">
                <label className="block text-sm font-medium text-gray-300">
                  Evidence Files
                </label>
                <div
                  onDragOver={handleDragOver}
                  onDragLeave={handleDragLeave}
                  onDrop={handleDrop}
                  className={`relative group border-2 border-dashed p-8 text-center transition-all duration-200 ${
                    isDragging 
                      ? 'border-ibm-blue bg-ibm-blue/5' 
                      : 'border-gray-600 bg-ibm-dark hover:border-gray-400'
                  }`}
                >
                  <input type="file" multiple accept=".csv" className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" onChange={(e) => {
                      if (e.target.files) {
                         const mockDrop = { preventDefault: () => {}, dataTransfer: { files: e.target.files } } as unknown as React.DragEvent;
                         handleDrop(mockDrop);
                      }
                  }} />
                  <div className="flex flex-col items-center space-y-4">
                    <div className={`p-3 rounded-full transition-colors ${isDragging ? 'text-ibm-blue' : 'text-gray-400 group-hover:text-white'}`}>
                      <Upload className="w-8 h-8" />
                    </div>
                    <div>
                      <p className="text-base font-medium text-gray-200">
                        Drag & drop CSV files here
                      </p>
                      <p className="text-sm text-gray-500 mt-1">
                        Supported: Transactions, Calls, Devices, IPs
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Right Column: Uploaded Files & Actions */}
            <div className="flex flex-col justify-between space-y-8 bg-ibm-dark/50 p-6 border border-gray-700/50">
              
              <div className="space-y-4 flex-1">
                <h3 className="text-sm font-medium text-gray-300 flex items-center">
                  Detected Evidence
                  {files.length > 0 && (
                    <span className="ml-3 px-2 py-0.5 bg-ibm-blue/20 text-ibm-blue text-xs font-semibold">{files.length}</span>
                  )}
                </h3>
                
                {files.length === 0 ? (
                  <div className="h-48 flex items-center justify-center border border-dashed border-gray-700 text-gray-500 text-sm">
                    No evidence uploaded yet.
                  </div>
                ) : (
                  <div className="space-y-3 max-h-[300px] overflow-y-auto pr-2 custom-scrollbar">
                    {files.map(file => (
                      <div key={file.id} className="flex items-center justify-between p-3 bg-ibm-gray border border-gray-700 hover:border-gray-500 transition-colors group">
                        <div className="flex items-center space-x-3 overflow-hidden">
                          <FileCheck className="w-5 h-5 text-ibm-blue flex-shrink-0" />
                          <div className="min-w-0">
                            <p className="text-sm font-medium text-gray-200 truncate">{file.name}</p>
                            <div className="flex items-center space-x-2 mt-1">
                              <span className="text-[10px] uppercase font-bold text-gray-400">{file.type}</span>
                              <span className="text-gray-600 text-xs">•</span>
                              <span className="text-gray-500 text-xs">{file.recordCount} rec</span>
                            </div>
                          </div>
                        </div>
                        <button 
                          onClick={() => removeFile(file.id)}
                          className="p-2 text-gray-500 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-all flex-shrink-0"
                          title="Remove file"
                        >
                          <X className="w-4 h-4" />
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* BOB Primary Action Button */}
              <div className="pt-6 border-t border-gray-700 w-full">
                <button
                  disabled={!caseName || files.length === 0 || isStarting}
                  onClick={startInvestigation}
                  className={`relative overflow-hidden w-full flex items-center justify-between px-6 py-4 transition-all duration-300 font-medium ${
                    !caseName || files.length === 0
                      ? 'bg-gray-800 text-gray-500 cursor-not-allowed'
                      : 'bg-bob-orange hover:bg-bob-orange-hover text-white shadow-lg shadow-bob-orange/20 hover:shadow-bob-orange/40'
                  }`}
                >
                  <span className={`text-lg ${isStarting ? 'opacity-0' : 'opacity-100'}`}>
                    Start Investigation
                  </span>
                  
                  {!isStarting && (
                    <Play className="w-5 h-5 fill-current" />
                  )}

                  {isStarting && (
                    <div className="absolute inset-0 flex items-center justify-center bg-bob-orange-hover">
                      <Activity className="w-6 h-6 animate-pulse mr-3" />
                      <span className="animate-pulse font-medium text-lg">Initializing Bob Agent...</span>
                    </div>
                  )}
                </button>
              </div>

            </div>
          </div>
          
        </div>
      </div>
    </div>
  );
}
