"use client";

import { motion } from "framer-motion";
import { 
  BrainCircuit, 
  TrendingUp, 
  GraduationCap, 
  Users, 
  ShieldAlert, 
  CheckCircle, 
  GitMerge,
  Search,
  Zap,
  Award
} from "lucide-react";

export default function Features() {
  const features = [
    { title: "Semantic Matching", desc: "Understands the context of skills rather than just keyword string matches.", icon: <BrainCircuit /> },
    { title: "Career Intelligence", desc: "Analyzes career progression and trajectory mapping from junior to senior roles.", icon: <TrendingUp /> },
    { title: "Behavior Intelligence", desc: "Detects leadership qualities, teamwork, and positive workplace signals.", icon: <Users /> },
    { title: "Fraud Detection", desc: "Identifies keyword stuffing and overlapping suspicious employment timelines.", icon: <ShieldAlert /> },
    { title: "Consistency Validator", desc: "Ensures dates and educational timelines align logically without impossible overlaps.", icon: <CheckCircle /> },
    { title: "Hybrid Scoring", desc: "Merges multiple AI intelligence models into one holistic candidate score.", icon: <GitMerge /> },
    { title: "Explainable AI", desc: "Generates deterministic human-readable summaries explaining exactly why a candidate was chosen.", icon: <Search /> },
    { title: "Offline Processing", desc: "Runs 100% locally on CPU without external API dependencies or data leaks.", icon: <Zap /> },
    { title: "Education Analyzer", desc: "Extracts and evaluates relevant degrees and certifications accurately.", icon: <GraduationCap /> },
    { title: "Top-K Ranking", desc: "Extremely fast heap-based ranking sorting 100,000 candidates in milliseconds.", icon: <Award /> },
  ];

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  };

  const item = {
    hidden: { opacity: 0, y: 20 },
    show: { opacity: 1, y: 0, transition: { duration: 0.5 } }
  };

  return (
    <section className="py-24 relative z-10 bg-bg-dark/50" id="features">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-5xl font-bold mb-6">Powered by <span className="text-gradient">Advanced Modules</span></h2>
          <p className="text-xl text-gray-400 max-w-3xl mx-auto">
            10 distinct architectural layers work together in harmony to evaluate candidates holistically.
          </p>
        </div>

        <motion.div 
          variants={container}
          initial="hidden"
          whileInView="show"
          viewport={{ once: true, margin: "-100px" }}
          className="grid md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6"
        >
          {features.map((feat, i) => (
            <motion.div 
              key={i} 
              variants={item}
              whileHover={{ scale: 1.03, y: -5 }}
              className="glass-card p-6 border-white/5 hover:border-primary/40 group transition-all duration-300"
            >
              <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center text-primary mb-4 group-hover:scale-110 group-hover:bg-primary group-hover:text-white transition-all duration-300">
                {feat.icon}
              </div>
              <h3 className="text-xl font-bold text-white mb-2">{feat.title}</h3>
              <p className="text-sm text-gray-400 leading-relaxed">{feat.desc}</p>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
