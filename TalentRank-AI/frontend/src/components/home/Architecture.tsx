"use client";

import { motion } from "framer-motion";
import { ArrowDown } from "lucide-react";

export default function Architecture() {
  const pipeline = [
    { name: "Job Description", desc: "Input DOCX or text" },
    { name: "Requirement Extraction", desc: "Regex & NER Skills parsing" },
    { name: "Candidate Streaming", desc: "Memory-efficient ijson stream" },
    { name: "Stage 1: Sparse Retrieval", desc: "TF-IDF Vectorization" },
    { name: "Top 5000 Filter", desc: "Reduces 100k -> 5k" },
    { name: "Stage 2: Semantic Matching", desc: "all-MiniLM-L6-v2 Embeddings" },
    { name: "Stage 3: Hybrid Scoring", desc: "Fusing 6 distinct AI Modules" },
    { name: "Stage 4: Top-K Ranking", desc: "Heap-based sorting" },
    { name: "Stage 5: Explainable AI", desc: "Generating reasoning string" },
    { name: "Submission CSV", desc: "Top-100 Final Output" }
  ];

  return (
    <section className="py-24 relative z-10" id="architecture">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-5xl font-bold mb-6">Interactive <span className="text-gradient">Pipeline</span></h2>
          <p className="text-xl text-gray-400">Follow the data flow from 100,000 raw JSON candidates down to the Top-100.</p>
        </div>

        <div className="flex flex-col items-center">
          {pipeline.map((step, i) => (
            <motion.div 
              key={i}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.5, delay: i * 0.1 }}
              className="flex flex-col items-center w-full max-w-md"
            >
              <motion.div 
                whileHover={{ scale: 1.05 }}
                className="w-full glass-card p-4 border-primary/20 hover:border-primary/60 text-center relative group cursor-crosshair"
              >
                <h4 className="text-lg font-bold text-white group-hover:text-primary transition-colors">{step.name}</h4>
                <div className="absolute top-1/2 left-[105%] -translate-y-1/2 w-48 p-3 glassmorphism rounded-lg text-xs text-gray-300 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-20 shadow-xl border-accent/30 hidden md:block">
                  {step.desc}
                </div>
              </motion.div>
              
              {i < pipeline.length - 1 && (
                <div className="my-2 h-8 flex items-center justify-center">
                  <motion.div
                    animate={{ y: [0, 5, 0] }}
                    transition={{ repeat: Infinity, duration: 1.5 }}
                  >
                    <ArrowDown className="text-primary/50 h-6 w-6" />
                  </motion.div>
                </div>
              )}
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
