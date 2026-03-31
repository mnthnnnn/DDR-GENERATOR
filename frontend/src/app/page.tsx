"use client";

import { useState, useEffect } from "react";
import { UploadCloud, FileText, Activity, CheckCircle, RefreshCw } from "lucide-react";

export default function DDRGenerator() {
  const [inspectionFile, setInspectionFile] = useState<File | null>(null);
  const [thermalFile, setThermalFile] = useState<File | null>(null);
  
  // 0: idle, 1: parsing, 2: ai running, 3: formatting, 4: complete, -1: error
  const [step, setStep] = useState<number>(0);
  const [errorMsg, setErrorMsg] = useState("");
  const [phraseIdx, setPhraseIdx] = useState(0);

  const loadingPhrases = [
    "Crunching structural dimensions...",
    "Aligning thermal gradients...",
    "Synthesizing multimodal diagnostics...",
    "Parsing pixel vectors...",
    "Compiling Corporate PDF Layouts...",
    "Reticulating document splines...",
    "Weaving image overlays...",
    "Almost there... generating PDF."
  ];

  useEffect(() => {
    let interval: any;
    if (step > 0 && step < 4 && step !== -1) {
      interval = setInterval(() => {
        setPhraseIdx(p => (p + 1) % loadingPhrases.length);
      }, 2000);
    }
    return () => clearInterval(interval);
  }, [step]);

  const handleDrop = (e: React.DragEvent<HTMLDivElement>, setter: (f: File) => void) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setter(e.dataTransfer.files[0]);
    }
  };

  const handleGenerate = async () => {
    if (!inspectionFile || !thermalFile) {
      setErrorMsg("Both files are required.");
      return;
    }
    setErrorMsg("");
    setStep(1); // parsing

    const formData = new FormData();
    formData.append("inspection_file", inspectionFile);
    formData.append("thermal_file", thermalFile);

    try {
      // simulate artificial small delays for UX if the real processing is too fast
      setTimeout(() => { if(step < 2) setStep(2); }, 2000); 
      
      const res = await fetch("http://127.0.0.1:8000/api/generate-ddr", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || "Failed to generate report from backend.");
      }
      
      setStep(3); // Formatting

      const blob = await res.blob();
      
      // trigger download
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "Final_DDR_Report.pdf";
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      
      setStep(4); // complete

    } catch (err: any) {
      setStep(-1);
      setErrorMsg(err.message || "An unexpected error occurred.");
    }
  };

  function StepItem({ active, busy, icon, title, desc }: { active: boolean, busy: boolean, icon: React.ReactNode, title: string, desc: string }) {
    return (
      <div className={`flex gap-5 relative z-10 transition-all duration-500 ${active ? "opacity-100" : "opacity-40"}`}>
        <div className={`w-12 h-12 shrink-0 rounded-full flex items-center justify-center border-4 border-neutral-900 shadow-md transition-colors ${active ? "bg-white text-black" : "bg-neutral-800 text-neutral-500"}`}>
          {busy ? <RefreshCw className="w-5 h-5 animate-spin" /> : (active && !busy ? <CheckCircle className="w-5 h-5" /> : icon)}
        </div>
        <div className="pt-2">
          <h4 className="font-semibold text-neutral-100">{title}</h4>
          <p className="text-sm text-neutral-400">{desc}</p>
        </div>
      </div>
    )
  }

  return (
    <main className="min-h-screen bg-neutral-950 text-neutral-100 flex flex-col items-center justify-center p-6 font-sans">
      <div className="max-w-4xl w-full">
        <header className="text-center mb-12">
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight bg-gradient-to-br from-white to-neutral-400 bg-clip-text text-transparent mb-4">
            DDR Workflow Engine
          </h1>
          <p className="text-neutral-400 text-lg">
            Drag and drop your unstructured inspection and thermal scans to synthesize a professional diagnostic report natively.
          </p>
        </header>

        {/* Upload Zone */}
        {step === 0 && (
          <div className="grid md:grid-cols-2 gap-6 mb-8">
            <div 
              onDragOver={(e) => e.preventDefault()} 
              onDrop={(e) => handleDrop(e, setInspectionFile)}
              className="group relative flex flex-col items-center justify-center p-10 border-2 border-dashed border-neutral-700 rounded-2xl bg-neutral-900/50 hover:bg-neutral-800/60 hover:border-neutral-500 transition-all duration-300 cursor-pointer"
            >
              <FileText className="w-12 h-12 text-neutral-500 group-hover:text-blue-400 mb-4 transition-colors" />
              <h3 className="font-semibold text-lg mb-1">Inspection Report</h3>
              <p className="text-sm text-neutral-500 text-center mb-4">PDF containing tabular defect strings</p>
              <input type="file" accept="application/pdf" className="hidden" id="ins-up" onChange={(e) => e.target.files && setInspectionFile(e.target.files[0])} />
              <label htmlFor="ins-up" className="px-5 py-2.5 rounded-full bg-white/10 text-sm font-medium hover:bg-white/20 transition cursor-pointer">
                {inspectionFile ? inspectionFile.name : "Browse Files"}
              </label>
            </div>

            <div 
              onDragOver={(e) => e.preventDefault()} 
              onDrop={(e) => handleDrop(e, setThermalFile)}
              className="group relative flex flex-col items-center justify-center p-10 border-2 border-dashed border-neutral-700 rounded-2xl bg-neutral-900/50 hover:bg-neutral-800/60 hover:border-neutral-500 transition-all duration-300 cursor-pointer"
            >
              <UploadCloud className="w-12 h-12 text-neutral-500 group-hover:text-purple-400 mb-4 transition-colors" />
              <h3 className="font-semibold text-lg mb-1">Thermal Scans</h3>
              <p className="text-sm text-neutral-500 text-center mb-4">PDF containing raw metadata imagery</p>
              <input type="file" accept="application/pdf" className="hidden" id="thm-up" onChange={(e) => e.target.files && setThermalFile(e.target.files[0])} />
              <label htmlFor="thm-up" className="px-5 py-2.5 rounded-full bg-white/10 text-sm font-medium hover:bg-white/20 transition cursor-pointer">
                {thermalFile ? thermalFile.name : "Browse Files"}
              </label>
            </div>
          </div>
        )}

        {/* Stepper Zone */}
        {step > 0 && (
          <div className="bg-neutral-900/80 rounded-3xl p-8 mb-8 border border-neutral-800 backdrop-blur-sm max-w-xl mx-auto shadow-2xl animate-in fade-in zoom-in duration-500">
            <h3 className="text-2xl font-semibold mb-8 text-center text-white">
              {step === 4 ? "Generation Complete" : "Synthesizing Report..."}
            </h3>
            
            <div className="space-y-8 relative pl-4">
              <div className="absolute left-10 top-6 bottom-6 w-px bg-neutral-700" />
              
              <StepItem 
                active={step >= 1} 
                busy={step === 1} 
                icon={<FileText className="w-5 h-5" />} 
                title="Parsing Binary Payloads" 
                desc="Extracting textual and graphic components from PDF chunks."
              />
              <StepItem 
                active={step >= 2} 
                busy={step === 2} 
                icon={<Activity className="w-5 h-5" />} 
                title="Gemini AI Analysis" 
                desc="Aligning matrix dependencies via strict logical merging strings."
              />
              <StepItem 
                active={step >= 3} 
                busy={step === 3} 
                icon={<RefreshCw className="w-5 h-5" />} 
                title="Formatting FPDF Output" 
                desc="Compositing client-friendly text beside raw localized visual assets."
              />
            </div>
          </div>
        )}

        {/* Bottom Actions */}
        <div className="flex flex-col items-center justify-center gap-6 mt-6 min-h-[100px]">
          {errorMsg && <p className="text-red-300 text-sm bg-red-950/50 border border-red-900 px-6 py-3 rounded-xl font-medium shadow-lg max-w-lg text-center animate-pulse">{errorMsg}</p>}
          
          {step === 0 && (
            <button 
              onClick={handleGenerate}
              className="px-10 py-4 bg-white text-black font-bold text-lg rounded-full hover:bg-neutral-200 transition-all hover:-translate-y-1 shadow-[0_0_40px_-5px_rgba(255,255,255,0.3)] disabled:opacity-50"
            >
              Generate Magic Workflow
            </button>
          )}

          {step === 4 && (
            <button 
              onClick={() => {setStep(0); setInspectionFile(null); setThermalFile(null); setErrorMsg("");}}
              className="px-8 py-3 bg-neutral-800 text-white rounded-full hover:bg-neutral-700 transition font-medium border border-neutral-700"
            >
              Process Another Report
            </button>
          )}

          {(step > 0 && step < 4 && step !== -1) && (
            <p className="text-blue-300 animate-pulse text-lg font-semibold tracking-wide text-center drop-shadow-lg">{loadingPhrases[phraseIdx]}</p>
          )}
          
          {step === -1 && (
             <button onClick={() => setStep(0)} className="px-8 py-3 bg-neutral-800 text-white rounded-full hover:bg-neutral-700 transition border border-neutral-700">Try Again</button>
          )}
        </div>
      </div>
    </main>
  );
}
