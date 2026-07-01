"use client";

import { motion } from "framer-motion";
import { UploadCloud, Play, Settings2, Activity, Cpu, Database, Clock } from "lucide-react";
import GlowingButton from "@/components/ui/GlowingButton";

export default function Dashboard() {
  return (
    <div className="pt-24 pb-12 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold">AI <span className="text-gradient">Dashboard</span></h1>
        <p className="text-gray-400">Control center for offline intelligence scoring.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Panel - Config */}
        <div className="lg:col-span-3 space-y-6">
          <div className="glass-card p-6 border-white/5">
            <h3 className="font-bold flex items-center gap-2 mb-4"><UploadCloud className="h-5 w-5 text-primary" /> Inputs</h3>
            <div className="space-y-4">
              <div className="border border-dashed border-white/20 rounded-lg p-4 text-center text-sm text-gray-400 hover:border-primary/50 cursor-pointer transition-colors">
                Drop Job Description (.docx)
              </div>
              <div className="border border-dashed border-white/20 rounded-lg p-4 text-center text-sm text-gray-400 hover:border-primary/50 cursor-pointer transition-colors">
                Drop Candidates (.jsonl)
              </div>
            </div>
          </div>

          <div className="glass-card p-6 border-white/5">
            <h3 className="font-bold flex items-center gap-2 mb-4"><Settings2 className="h-5 w-5 text-accent" /> Weights</h3>
            <div className="space-y-4 text-sm">
              <div>
                <div className="flex justify-between mb-1"><span>Semantic</span><span className="text-primary">35%</span></div>
                <div className="w-full bg-white/10 rounded-full h-1.5"><div className="bg-primary h-1.5 rounded-full w-[35%]"></div></div>
              </div>
              <div>
                <div className="flex justify-between mb-1"><span>Career</span><span className="text-secondary">20%</span></div>
                <div className="w-full bg-white/10 rounded-full h-1.5"><div className="bg-secondary h-1.5 rounded-full w-[20%]"></div></div>
              </div>
              <div>
                <div className="flex justify-between mb-1"><span>Experience</span><span className="text-blue-400">15%</span></div>
                <div className="w-full bg-white/10 rounded-full h-1.5"><div className="bg-blue-400 h-1.5 rounded-full w-[15%]"></div></div>
              </div>
              <div>
                <div className="flex justify-between mb-1"><span>Behavior</span><span className="text-accent">15%</span></div>
                <div className="w-full bg-white/10 rounded-full h-1.5"><div className="bg-accent h-1.5 rounded-full w-[15%]"></div></div>
              </div>
            </div>
          </div>
        </div>

        {/* Center Panel - Pipeline */}
        <div className="lg:col-span-6">
          <div className="glass-card p-6 border-white/5 h-full relative overflow-hidden flex flex-col justify-center items-center">
            {/* Background elements */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-64 h-64 bg-primary/10 rounded-full blur-3xl"></div>
            
            <h3 className="absolute top-6 left-6 font-bold flex items-center gap-2"><Activity className="h-5 w-5 text-success" /> Live Processing</h3>
            
            <div className="mt-8 space-y-6 w-full max-w-sm">
              {["Parsing JD", "Streaming Candidates", "TF-IDF Retrieval", "Semantic Embeddings", "Hybrid Scoring", "Heap Ranking"].map((step, i) => (
                <div key={i} className="flex items-center gap-4">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold ${i < 3 ? 'bg-success text-white shadow-[0_0_10px_rgba(16,185,129,0.5)]' : i === 3 ? 'bg-primary text-white animate-pulse' : 'bg-white/10 text-gray-500'}`}>
                    {i + 1}
                  </div>
                  <div className="flex-1">
                    <div className="flex justify-between text-sm mb-1">
                      <span className={i < 3 ? "text-white" : i === 3 ? "text-primary" : "text-gray-500"}>{step}</span>
                      {i < 3 && <span className="text-xs text-success">Done</span>}
                      {i === 3 && <span className="text-xs text-primary animate-pulse">45%</span>}
                    </div>
                    <div className="w-full bg-white/5 rounded-full h-1">
                      <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: i < 3 ? "100%" : i === 3 ? "45%" : "0%" }}
                        className={`h-1 rounded-full ${i < 3 ? 'bg-success' : 'bg-primary'}`}
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="mt-12">
              <GlowingButton href="/candidates" icon={<Play className="h-4 w-4" />}>View Results</GlowingButton>
            </div>
          </div>
        </div>

        {/* Right Panel - Stats */}
        <div className="lg:col-span-3 space-y-6">
          <div className="glass-card p-6 border-white/5">
            <h3 className="font-bold flex items-center gap-2 mb-6"><Cpu className="h-5 w-5 text-orange-400" /> System Metrics</h3>
            <div className="grid grid-cols-2 gap-4">
              <div className="text-center p-3 bg-white/5 rounded-lg border border-white/5">
                <div className="text-2xl font-bold text-white">45%</div>
                <div className="text-xs text-gray-400">CPU Usage</div>
              </div>
              <div className="text-center p-3 bg-white/5 rounded-lg border border-white/5">
                <div className="text-2xl font-bold text-white">1.2GB</div>
                <div className="text-xs text-gray-400">RAM (Streaming)</div>
              </div>
              <div className="text-center p-3 bg-white/5 rounded-lg border border-white/5">
                <div className="text-2xl font-bold text-success">5,000</div>
                <div className="text-xs text-gray-400">Filtered Pool</div>
              </div>
              <div className="text-center p-3 bg-white/5 rounded-lg border border-white/5">
                <div className="text-2xl font-bold text-accent">100k</div>
                <div className="text-xs text-gray-400">Total Processed</div>
              </div>
            </div>
          </div>

          <div className="glass-card p-6 border-white/5">
            <h3 className="font-bold flex items-center gap-2 mb-4"><Clock className="h-5 w-5 text-secondary" /> Runtime</h3>
            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-gray-400">Phase 1 (TF-IDF)</span>
                <span className="font-mono">81.7s</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-400">Phase 2 (Semantic)</span>
                <span className="font-mono text-primary animate-pulse">Running...</span>
              </div>
              <div className="flex justify-between text-sm border-t border-white/10 pt-2 mt-2">
                <span className="font-bold">Total Elapsed</span>
                <span className="font-mono font-bold">04:12</span>
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
