"use client";

import { motion } from "framer-motion";
import { ArrowDown } from "lucide-react";

export default function About() {
  return (
    <section className="py-24 relative z-10" id="about">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-5xl font-bold mb-6">The <span className="text-gradient">Problem</span> with Traditional ATS</h2>
          <p className="text-xl text-gray-400 max-w-3xl mx-auto">
            Traditional Applicant Tracking Systems rely on keyword matching, leading to highly qualified candidates being rejected simply because they didn&apos;t use the exact words from the job description.
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-12 items-center">
          {/* Traditional ATS */}
          <motion.div 
            whileHover={{ scale: 1.02 }}
            className="glass-card p-8 border-red-500/20 shadow-[0_0_30px_rgba(239,68,68,0.1)] relative overflow-hidden"
          >
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-red-500/50 to-orange-500/50" />
            <h3 className="text-2xl font-bold text-white mb-8 text-center">Traditional ATS</h3>
            
            <div className="space-y-4">
              {["Keyword Matching", "Resume Filtering", "False Rejections"].map((step, i) => (
                <div key={i} className="flex flex-col items-center">
                  <div className="w-full bg-red-950/30 border border-red-500/20 text-red-200 py-4 px-6 rounded-lg text-center font-medium">
                    {step}
                  </div>
                  {i < 2 && <ArrowDown className="text-red-500/50 my-2 h-6 w-6" />}
                </div>
              ))}
            </div>
          </motion.div>

          {/* TalentRank AI */}
          <motion.div 
            whileHover={{ scale: 1.02 }}
            className="glass-card p-8 border-primary/30 glow-primary relative overflow-hidden"
          >
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-primary to-accent" />
            <h3 className="text-2xl font-bold text-white mb-8 text-center">TalentRank AI</h3>
            
            <div className="space-y-3">
              {["Semantic Understanding", "Career Intelligence", "Behavior Analysis", "Fraud Detection", "Explainable Ranking"].map((step, i) => (
                <div key={i} className="flex flex-col items-center">
                  <div className="w-full bg-primary/10 border border-primary/30 text-blue-100 py-3 px-6 rounded-lg text-center font-medium shadow-[0_0_15px_rgba(59,130,246,0.15)]">
                    {step}
                  </div>
                  {i < 4 && <ArrowDown className="text-primary/50 my-1 h-5 w-5" />}
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}
