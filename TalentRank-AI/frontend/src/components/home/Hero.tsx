"use client";

import { motion } from "framer-motion";
import GlowingButton from "@/components/ui/GlowingButton";
import { ArrowRight, Cpu, Network } from "lucide-react";

export default function Hero() {
  return (
    <section className="relative pt-32 pb-20 lg:pt-48 lg:pb-32 overflow-hidden">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 text-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-full glassmorphism border-primary/30 text-primary mb-8"
        >
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-primary"></span>
          </span>
          <span className="text-sm font-semibold tracking-wide uppercase">Built for INDIA RUNS Challenge</span>
        </motion.div>

        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.1 }}
          className="text-5xl md:text-7xl font-extrabold tracking-tight mb-6"
        >
          <span className="block text-white mb-2">Discover Talent with</span>
          <span className="text-gradient">Explainable Hybrid AI</span>
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          className="mt-6 text-xl text-gray-300 max-w-3xl mx-auto leading-relaxed"
        >
          TalentRank AI is an intelligent recruitment platform designed to evaluate and rank the best candidates using semantic understanding, career intelligence, behavioral analytics, and fraud detection.
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3 }}
          className="mt-10 flex flex-col sm:flex-row gap-4 justify-center"
        >
          <GlowingButton href="/dashboard" icon={<ArrowRight className="h-5 w-5" />}>
            Try Live Demo
          </GlowingButton>
          <GlowingButton href="#architecture" variant="secondary" icon={<Network className="h-5 w-5" />}>
            View Architecture
          </GlowingButton>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.5 }}
          className="mt-20 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto"
        >
          {[
            { value: "100K+", label: "Candidate Profiles" },
            { value: "Top-100", label: "Intelligent Ranking" },
            { value: "100%", label: "Offline AI", icon: <Cpu className="inline w-4 h-4 text-accent ml-1" /> },
            { value: "CPU Only", label: "Explainable AI" },
          ].map((stat, i) => (
            <div key={i} className="glass-card p-6 border-white/5 hover:border-primary/30 transition-colors">
              <div className="text-3xl md:text-4xl font-bold text-white mb-2">
                {stat.value}{stat.icon}
              </div>
              <div className="text-sm text-gray-400 font-medium">{stat.label}</div>
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
