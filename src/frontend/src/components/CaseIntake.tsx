import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation } from '@tanstack/react-query';
import { apiClient } from '../api/client';
import { Upload, Play, FileCheck, X, Activity, User, FileText, ShieldAlert } from 'lucide-react';

interface UploadedFile {
  id: string;
  name: string;
  size: string;
  type: string;
  recordCount: number;
}

export function CaseIntake() {
  const navigate = useNavigate();
  const [caseName, setCaseName] = useState('');
  const [investigatorName, setInvestigatorName] = useState('');
  const [investigationDate, setInvestigationDate] = useState(new Date().toISOString().split('T')[0]);
  const [caseDescription, setCaseDescription] = useState('');
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [isDragging, setIsDragging] = useState(false);

  const mutation = useMutation({
    mutationFn: (payload: any) => apiClient.submitCase(payload),
    onSuccess: (data: any) => {
      // Once submitted, navigate to the dashboard for that case ID
      // This will trigger the polling screen automatically!
      navigate(`/dashboard/${data.case_id}`);
    },
    onError: (error) => {
      alert("Failed to initialize engine. Please check backend logs. Error: " + error.message);
    }
  });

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
    
    mutation.mutate({
      caseName,
      investigatorName,
      investigationDate,
      caseDescription,
      files
    });
  };

  const isStarting = mutation.isPending;

  return (
    <div className="min-h-screen bg-[#0e0e0e] text-gray-100 flex flex-col items-center py-10 px-4 sm:px-6 lg:px-8 font-sans w-full relative">
      
      {/* Background radial gradient for premium feel */}
      <div className="absolute inset-0 z-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-ibm-blue/10 via-[#0e0e0e] to-[#0e0e0e] pointer-events-none" />

      <div className="relative z-10 w-full max-w-6xl flex flex-col items-center">
        
        {/* Header */}
        <div className="w-full flex items-center justify-between mb-10 pb-6 border-b border-gray-800/60">
          <div className="flex items-center space-x-3">
             <ShieldAlert className="w-8 h-8 text-gemini-orange" />
             <div className="flex flex-col justify-center">
                <span className="text-3xl font-black tracking-[0.15em] text-transparent bg-clip-text bg-gradient-to-r from-white to-gray-400 leading-none">ARRAKIS</span>
                <span className="text-[10px] text-ibm-blue font-bold tracking-[0.2em] uppercase mt-1">Intelligence Platform</span>
             </div>
          </div>
          
          <div className="flex items-center space-x-4">
             <div className="flex items-center space-x-2 text-xs font-semibold tracking-wider text-gray-400 uppercase bg-[#1a1a1a] border border-gray-800 px-3 py-1.5 rounded-md">
                <span className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
                <span>Google Gemini Active</span>
             </div>
             
             <div className="h-6 w-px bg-gray-800"></div>
             
             {/* Sleek Partnership Badge */}
             <div className="flex items-center space-x-3 text-sm font-bold tracking-tight">
                <span className="text-ibm-blue">Google</span>
                <span className="text-gray-600 font-light">x</span>
                <span className="text-gemini-orange flex items-center">
                  <div className="w-5 h-5 bg-gemini-orange text-white flex items-center justify-center rounded-sm mr-1.5 text-xs">B</div>
                  GEMINI
                </span>
             </div>
          </div>
        </div>

        {/* Form Container */}
        <div className="w-full grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Left Column: Form Details (8 columns wide) */}
          <div className="lg:col-span-8 flex flex-col space-y-6">
            
            <div>
              <h1 className="text-3xl font-light tracking-tight text-white mb-2">
                New <span className="font-semibold">Investigation</span>
              </h1>
              <p className="text-gray-400 text-sm">
                Provide case details and upload structured evidence logs to build the relationship graph.
              </p>
            </div>

            <div className="bg-[#161616] border border-gray-800/80 rounded-xl p-6 sm:p-8 space-y-6 shadow-xl">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                
                {/* Case Name */}
                <div className="space-y-1.5">
                  <label htmlFor="case-name" className="block text-xs font-semibold tracking-wider text-gray-400 uppercase">
                    Case Name <span className="text-red-500">*</span>
                  </label>
                  <input
                    id="case-name"
                    type="text"
                    value={caseName}
                    onChange={(e) => setCaseName(e.target.value)}
                    placeholder="e.g. Jamtara SIM Swap Network"
                    className="w-full bg-[#1e1e1e] border border-gray-700 rounded-lg px-4 py-3 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-ibm-blue focus:border-ibm-blue transition-all"
                  />
                </div>

                {/* Date */}
                <div className="space-y-1.5">
                  <label htmlFor="investigation-date" className="block text-xs font-semibold tracking-wider text-gray-400 uppercase">
                    Date <span className="text-red-500">*</span>
                  </label>
                  <div className="relative">
                    <input
                      id="investigation-date"
                      type="date"
                      value={investigationDate}
                      onChange={(e) => setInvestigationDate(e.target.value)}
                      className="w-full bg-[#1e1e1e] border border-gray-700 rounded-lg px-4 py-3 text-sm text-white focus:outline-none focus:ring-1 focus:ring-ibm-blue focus:border-ibm-blue transition-all"
                      style={{ colorScheme: 'dark' }}
                    />
                  </div>
                </div>

                {/* Investigator */}
                <div className="space-y-1.5">
                  <label htmlFor="investigator-name" className="block text-xs font-semibold tracking-wider text-gray-400 uppercase">
                    Lead Investigator <span className="text-red-500">*</span>
                  </label>
                  <div className="relative">
                    <User className="absolute left-3.5 top-3.5 w-4 h-4 text-gray-500 pointer-events-none" />
                    <input
                      id="investigator-name"
                      type="text"
                      value={investigatorName}
                      onChange={(e) => setInvestigatorName(e.target.value)}
                      placeholder="e.g. Inspector Sharma"
                      className="w-full bg-[#1e1e1e] border border-gray-700 rounded-lg pl-10 pr-4 py-3 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-ibm-blue focus:border-ibm-blue transition-all"
                    />
                  </div>
                </div>

                {/* Description */}
                <div className="space-y-1.5">
                  <label htmlFor="case-description" className="block text-xs font-semibold tracking-wider text-gray-400 uppercase">
                    Objectives
                  </label>
                  <div className="relative">
                    <FileText className="absolute left-3.5 top-3.5 w-4 h-4 text-gray-500 pointer-events-none" />
                    <input
                      id="case-description"
                      type="text"
                      value={caseDescription}
                      onChange={(e) => setCaseDescription(e.target.value)}
                      placeholder="Brief overview..."
                      className="w-full bg-[#1e1e1e] border border-gray-700 rounded-lg pl-10 pr-4 py-3 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-ibm-blue focus:border-ibm-blue transition-all"
                    />
                  </div>
                </div>
              </div>

              {/* Upload Dropzone */}
              <div className="pt-2">
                <label className="block text-xs font-semibold tracking-wider text-gray-400 uppercase mb-2">
                  Evidence Files (CSV) <span className="text-red-500">*</span>
                </label>
                <div
                  onDragOver={handleDragOver}
                  onDragLeave={handleDragLeave}
                  onDrop={handleDrop}
                  className={`relative group border-2 border-dashed rounded-xl p-8 text-center transition-all duration-200 ${
                    isDragging 
                      ? 'border-ibm-blue bg-ibm-blue/10' 
                      : 'border-gray-700 bg-[#1e1e1e] hover:border-gray-500 hover:bg-[#222]'
                  }`}
                >
                  <input type="file" multiple accept=".csv" className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" onChange={(e) => {
                      if (e.target.files) {
                         const mockDrop = { preventDefault: () => {}, dataTransfer: { files: e.target.files } } as unknown as React.DragEvent;
                         handleDrop(mockDrop);
                      }
                  }} />
                  <div className="flex flex-col items-center space-y-3">
                    <div className={`p-3 rounded-full bg-[#2a2a2a] transition-colors ${isDragging ? 'text-ibm-blue' : 'text-gray-400 group-hover:text-white'}`}>
                      <Upload className="w-6 h-6" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-200">
                        Click or drag CSV files here
                      </p>
                      <p className="text-xs text-gray-500 mt-1">
                        Transactions, CDRs, Device Logs, IPs
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column: Uploaded Files & Actions (4 columns wide) */}
          <div className="lg:col-span-4 flex flex-col h-full">
            <div className="bg-[#161616] border border-gray-800/80 rounded-xl p-6 shadow-xl flex flex-col h-full min-h-[480px]">
              
              <div className="flex flex-col flex-1">
                <div className="flex items-center justify-between mb-4 pb-4 border-b border-gray-800">
                  <h3 className="text-sm font-semibold tracking-wide text-gray-300">
                    Staged Evidence
                  </h3>
                  <span className="px-2 py-0.5 bg-[#1e1e1e] border border-gray-700 rounded-md text-gray-300 text-xs font-medium">
                    {files.length} Files
                  </span>
                </div>
                
                {files.length === 0 ? (
                  <div className="flex-1 flex flex-col items-center justify-center text-center px-4">
                    <div className="w-12 h-12 rounded-full bg-[#1e1e1e] flex items-center justify-center mb-3 border border-gray-800">
                       <FileCheck className="w-5 h-5 text-gray-600" />
                    </div>
                    <p className="text-sm text-gray-400 font-medium">No files staged</p>
                    <p className="text-xs text-gray-600 mt-1">Upload evidence to begin analysis.</p>
                  </div>
                ) : (
                  <div className="space-y-2 flex-1 overflow-y-auto pr-2 custom-scrollbar">
                    {files.map(file => (
                      <div key={file.id} className="flex items-center justify-between p-3 bg-[#1e1e1e] border border-gray-700 rounded-lg hover:border-gray-500 transition-colors group">
                        <div className="flex items-center space-x-3 overflow-hidden">
                          <div className="p-1.5 bg-ibm-blue/10 rounded">
                             <FileCheck className="w-4 h-4 text-ibm-blue flex-shrink-0" />
                          </div>
                          <div className="min-w-0">
                            <p className="text-xs font-medium text-gray-200 truncate">{file.name}</p>
                            <div className="flex items-center space-x-2 mt-0.5">
                              <span className="text-[9px] uppercase font-bold text-gray-400">{file.type}</span>
                              <span className="text-[10px] text-gray-500">{file.recordCount} rec</span>
                            </div>
                          </div>
                        </div>
                        <button 
                          onClick={() => removeFile(file.id)}
                          className="p-1.5 text-gray-500 hover:text-red-400 hover:bg-red-400/10 rounded-md opacity-0 group-hover:opacity-100 transition-all flex-shrink-0"
                          title="Remove file"
                        >
                          <X className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Primary Action Button */}
              <div className="pt-6 mt-4 border-t border-gray-800">
                <button
                  disabled={!caseName || !investigatorName || files.length === 0 || isStarting}
                  onClick={startInvestigation}
                  className={`relative overflow-hidden w-full flex items-center justify-center px-6 py-3.5 rounded-lg transition-all duration-300 font-semibold text-sm ${
                    !caseName || !investigatorName || files.length === 0
                      ? 'bg-[#1e1e1e] text-gray-500 cursor-not-allowed border border-gray-700'
                      : 'bg-gemini-orange hover:bg-gemini-orange-hover text-white shadow-[0_0_15px_rgba(242,102,34,0.3)] hover:shadow-[0_0_25px_rgba(242,102,34,0.5)] border border-transparent'
                  }`}
                >
                  <span className={`flex items-center space-x-2 ${isStarting ? 'opacity-0' : 'opacity-100'}`}>
                    <span>Initialize Engine</span>
                    <Play className="w-4 h-4 fill-current" />
                  </span>

                  {isStarting && (
                    <div className="absolute inset-0 flex items-center justify-center bg-gemini-orange-hover">
                      <Activity className="w-4 h-4 animate-pulse mr-2" />
                      <span className="animate-pulse">Processing Data...</span>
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
