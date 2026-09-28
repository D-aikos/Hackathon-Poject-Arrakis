import React, { useState } from 'react';
import { Upload, Play, FileCheck, X, Activity, User, Calendar, FileText } from 'lucide-react';

interface UploadedFile {
  id: string;
  name: string;
  size: string;
  type: string;
  recordCount: number;
}

export function CaseIntake() {
  const [caseName, setCaseName] = useState('');
  const [investigatorName, setInvestigatorName] = useState('');
  const [investigationDate, setInvestigationDate] = useState(new Date().toISOString().split('T')[0]);
  const [caseDescription, setCaseDescription] = useState('');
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
    if (!caseName || !investigatorName || files.length === 0) return;
    setIsStarting(true);
    setTimeout(() => {
      setIsStarting(false);
      alert('Investigation Started! (Mock payload ready for Dev 1)');
    }, 2000);
  };

  return (
    <div className="min-h-screen bg-ibm-dark text-white flex flex-col items-center py-10 px-4 sm:px-6 lg:px-8 font-sans w-full">
      
      {/* Background accents */}
      <div className="fixed inset-0 z-0 overflow-hidden pointer-events-none">
        <div className="absolute top-[-10%] right-[-5%] w-[40%] h-[40%] rounded-full bg-ibm-blue/10 blur-[150px]" />
      </div>

      <div className="relative z-10 w-full max-w-6xl flex flex-col items-center">
        
        {/* Header - FraudGraph title Left, Logos Right */}
        <div className="w-full flex items-center justify-between mb-12 border-b border-gray-800 pb-6">
          <div className="flex flex-col">
             <div className="flex space-x-1 items-center">
                <span className="text-3xl font-bold tracking-tight text-white">Fraud</span>
                <span className="text-3xl font-light tracking-tight text-ibm-blue">Graph</span>
             </div>
             <span className="text-sm text-gray-500 mt-1">Next-Gen Intelligence Platform</span>
          </div>
          
          <div className="flex items-center space-x-6">
             <div className="text-sm text-gray-400 flex items-center space-x-2 border border-gray-800 rounded-full px-4 py-1.5 bg-ibm-gray/30 backdrop-blur">
                <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
                <span>Powered by IBM Bob</span>
             </div>
             {/* BOB and IBM Logos Representation */}
             <div className="flex items-center space-x-4 border-l border-gray-800 pl-6">
                 {/* IBM Carbon aesthetic logo block */}
                 <div className="text-xl font-black tracking-tighter text-ibm-blue flex items-center">
                    IBM
                 </div>
                 <div className="w-px h-6 bg-gray-700"></div>
                 {/* BOB Orange aesthetic logo block */}
                 <div className="flex items-center justify-center space-x-2">
                    <div className="w-8 h-8 bg-bob-orange flex items-center justify-center rounded shadow-sm">
                      <span className="font-bold text-lg text-white">B</span>
                    </div>
                    <span className="font-semibold tracking-tight text-bob-orange text-lg">BOB</span>
                 </div>
             </div>
          </div>
        </div>

        {/* Main Title Area */}
        <div className="w-full mb-8">
          <h1 className="text-3xl font-light tracking-tight text-white mb-2">
            Initialize <span className="font-semibold">Investigation</span>
          </h1>
          <p className="text-gray-400 text-base max-w-2xl">
            Provide case details and upload structured evidence logs to build the relationship graph.
          </p>
        </div>

        {/* Main Card (IBM Carbon Style) */}
        <div className="w-full bg-ibm-gray border border-gray-700 shadow-2xl p-8 lg:p-10">
          
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-10">
            
            {/* Left Column: Form Details (7 columns wide) */}
            <div className="lg:col-span-7 space-y-8">
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Case Name Input */}
                <div className="space-y-2">
                  <label htmlFor="case-name" className="block text-sm font-medium text-gray-300">
                    Case Name *
                  </label>
                  <input
                    id="case-name"
                    type="text"
                    value={caseName}
                    onChange={(e) => setCaseName(e.target.value)}
                    placeholder="e.g. Jamtara SIM Swap Network"
                    className="w-full bg-ibm-dark border-b-2 border-transparent hover:border-gray-500 focus:border-ibm-blue px-4 py-3 text-white placeholder-gray-600 focus:outline-none transition-colors"
                  />
                </div>

                {/* Investigation Date Input */}
                <div className="space-y-2">
                  <label htmlFor="investigation-date" className="block text-sm font-medium text-gray-300">
                    Investigation Date *
                  </label>
                  <div className="relative">
                    <input
                      id="investigation-date"
                      type="date"
                      value={investigationDate}
                      onChange={(e) => setInvestigationDate(e.target.value)}
                      className="w-full bg-ibm-dark border-b-2 border-transparent hover:border-gray-500 focus:border-ibm-blue px-4 py-3 text-white focus:outline-none transition-colors"
                      style={{ colorScheme: 'dark' }}
                    />
                    <Calendar className="absolute right-3 top-3.5 w-5 h-5 text-gray-500 pointer-events-none" />
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Investigator Name Input */}
                <div className="space-y-2">
                  <label htmlFor="investigator-name" className="block text-sm font-medium text-gray-300">
                    Lead Investigator *
                  </label>
                  <div className="relative">
                    <input
                      id="investigator-name"
                      type="text"
                      value={investigatorName}
                      onChange={(e) => setInvestigatorName(e.target.value)}
                      placeholder="e.g. Inspector Sharma"
                      className="w-full bg-ibm-dark border-b-2 border-transparent hover:border-gray-500 focus:border-ibm-blue px-4 py-3 text-white placeholder-gray-600 focus:outline-none transition-colors"
                    />
                    <User className="absolute right-3 top-3.5 w-5 h-5 text-gray-500 pointer-events-none" />
                  </div>
                </div>

                {/* Case Description */}
                <div className="space-y-2">
                  <label htmlFor="case-description" className="block text-sm font-medium text-gray-300">
                    Case Description / Objectives
                  </label>
                  <div className="relative">
                    <input
                      id="case-description"
                      type="text"
                      value={caseDescription}
                      onChange={(e) => setCaseDescription(e.target.value)}
                      placeholder="Brief overview of the investigation..."
                      className="w-full bg-ibm-dark border-b-2 border-transparent hover:border-gray-500 focus:border-ibm-blue px-4 py-3 text-white placeholder-gray-600 focus:outline-none transition-colors"
                    />
                    <FileText className="absolute right-3 top-3.5 w-5 h-5 text-gray-500 pointer-events-none" />
                  </div>
                </div>
              </div>

              {/* File Upload Area */}
              <div className="space-y-2 pt-4 border-t border-gray-800">
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Upload Evidence Files (CSV) *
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
                  <div className="flex flex-col items-center space-y-3">
                    <div className={`p-3 rounded-full transition-colors ${isDragging ? 'text-ibm-blue' : 'text-gray-400 group-hover:text-white'}`}>
                      <Upload className="w-8 h-8" />
                    </div>
                    <div>
                      <p className="text-base font-medium text-gray-200">
                        Drag & drop CSV evidence files here
                      </p>
                      <p className="text-sm text-gray-500 mt-1">
                        Supported: Transactions, Call Data Records (CDR), Device Logs, IPs
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Right Column: Uploaded Files & Actions (5 columns wide) */}
            <div className="lg:col-span-5 flex flex-col justify-between bg-ibm-dark/40 p-6 border border-gray-700/50 h-full min-h-[400px]">
              
              <div className="space-y-4 flex-1 flex flex-col">
                <h3 className="text-sm font-medium text-gray-300 flex items-center">
                  Detected Evidence
                  {files.length > 0 && (
                    <span className="ml-3 px-2 py-0.5 bg-ibm-blue/20 text-ibm-blue text-xs font-semibold">{files.length}</span>
                  )}
                </h3>
                
                {files.length === 0 ? (
                  <div className="flex-1 flex flex-col items-center justify-center border border-dashed border-gray-700 text-gray-500 text-sm p-8 text-center">
                    <FileCheck className="w-8 h-8 mb-3 opacity-20" />
                    <p>No evidence uploaded yet.</p>
                    <p className="text-xs mt-2 opacity-60">Add files to build the graph.</p>
                  </div>
                ) : (
                  <div className="space-y-2 flex-1 overflow-y-auto pr-2 custom-scrollbar">
                    {files.map(file => (
                      <div key={file.id} className="flex items-center justify-between p-3 bg-ibm-gray border border-gray-700 hover:border-gray-500 transition-colors group">
                        <div className="flex items-center space-x-3 overflow-hidden">
                          <FileCheck className="w-5 h-5 text-ibm-blue flex-shrink-0" />
                          <div className="min-w-0">
                            <p className="text-sm font-medium text-gray-200 truncate">{file.name}</p>
                            <div className="flex items-center space-x-2 mt-0.5">
                              <span className="text-[10px] uppercase font-bold text-gray-400">{file.type}</span>
                              <span className="text-gray-600 text-xs">•</span>
                              <span className="text-gray-500 text-[11px]">{file.recordCount} rec</span>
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
              <div className="pt-6 mt-4 border-t border-gray-700 w-full">
                <button
                  disabled={!caseName || !investigatorName || files.length === 0 || isStarting}
                  onClick={startInvestigation}
                  className={`relative overflow-hidden w-full flex items-center justify-between px-6 py-4 transition-all duration-300 font-medium ${
                    !caseName || !investigatorName || files.length === 0
                      ? 'bg-gray-800 text-gray-500 cursor-not-allowed border border-gray-700'
                      : 'bg-bob-orange hover:bg-bob-orange-hover text-white shadow-lg shadow-bob-orange/20 hover:shadow-bob-orange/40'
                  }`}
                >
                  <span className={`text-base ${isStarting ? 'opacity-0' : 'opacity-100'}`}>
                    Initialize Analysis Engine
                  </span>
                  
                  {!isStarting && (
                    <Play className="w-5 h-5 fill-current" />
                  )}

                  {isStarting && (
                    <div className="absolute inset-0 flex items-center justify-center bg-bob-orange-hover">
                      <Activity className="w-5 h-5 animate-pulse mr-3" />
                      <span className="animate-pulse font-medium text-base">Processing Data...</span>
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
