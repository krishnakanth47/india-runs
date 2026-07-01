"use client";

import { motion } from "framer-motion";
import { Book, Code, Terminal, Play } from "lucide-react";
import GlowingButton from "@/components/ui/GlowingButton";

export default function Docs() {
  return (
    <div className="pt-24 pb-12 max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="mb-12">
        <h1 className="text-4xl font-bold flex items-center gap-3 mb-4">
          <Book className="h-10 w-10 text-primary" />
          API <span className="text-gradient">& Documentation</span>
        </h1>
        <p className="text-xl text-gray-400">Everything you need to integrate and run TalentRank AI.</p>
      </div>

      <div className="space-y-8">
        
        <div className="glass-card p-8 border-white/5">
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2"><Terminal className="h-6 w-6 text-accent" /> Quick Start</h2>
          <p className="text-gray-300 mb-4">Run the offline pipeline locally. Requires Python 3.10+.</p>
          <div className="bg-bg-darker p-4 rounded-lg border border-white/10 font-mono text-sm text-gray-300 overflow-x-auto">
            <p><span className="text-pink-500">pip</span> install -r requirements.txt</p>
            <p><span className="text-pink-500">python</span> setup_models.py</p>
            <p><span className="text-pink-500">python</span> rank.py --candidates ./data/candidates.jsonl --out ./output/submission.csv</p>
          </div>
        </div>

        <div className="glass-card p-8 border-white/5">
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2"><Code className="h-6 w-6 text-secondary" /> Scoring Formula</h2>
          <p className="text-gray-300 mb-4">The final ranking is determined by a deterministic weighted average of our intelligence modules:</p>
          <div className="bg-bg-darker p-4 rounded-lg border border-white/10 font-mono text-sm overflow-x-auto">
            <span className="text-blue-400">FinalScore</span> = 
            (Semantic * <span className="text-green-400">0.35</span>) + 
            (Career * <span className="text-green-400">0.20</span>) + 
            (Experience * <span className="text-green-400">0.15</span>) + 
            (Behavior * <span className="text-green-400">0.15</span>) + 
            (Education * <span className="text-green-400">0.05</span>) + 
            (Consistency * <span className="text-green-400">0.10</span>)
          </div>
        </div>

        <div className="glass-card p-8 border-white/5 text-center">
          <h2 className="text-2xl font-bold mb-4">Ready to test?</h2>
          <p className="text-gray-300 mb-6 max-w-xl mx-auto">Download the full technical architecture report, or navigate to our live interactive AI Dashboard.</p>
          <div className="flex justify-center gap-4">
            <GlowingButton href="/dashboard" icon={<Play className="h-5 w-5" />}>
              Open Dashboard
            </GlowingButton>
          </div>
        </div>

      </div>
    </div>
  );
}
