"use client";

import { motion } from "framer-motion";
import { AlertTriangle, Clock, Activity, AlertOctagon, Info } from "lucide-react";

export default function FraudDetection() {
  const frauds = [
    { id: "CAND_0012399", type: "Timeline Conflict", severity: "High", desc: "Candidate lists three overlapping full-time senior roles between 2021-2023.", score: 0.12 },
    { id: "CAND_0099412", type: "Keyword Stuffing", severity: "Medium", desc: "Profile contains 45 repetitive technical keywords back-to-back without context.", score: 0.45 },
    { id: "CAND_0034421", type: "Experience Inflation", severity: "Medium", desc: "Graduated in 2022 but claims 8 years of Senior AI Engineering experience.", score: 0.38 },
  ];

  return (
    <div className="pt-24 pb-12 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold flex items-center gap-3">
          <AlertOctagon className="h-8 w-8 text-red-500" />
          Fraud <span className="text-gradient">Detection Module</span>
        </h1>
        <p className="text-gray-400 mt-2">Suspicious profiles automatically flagged and penalized by the Consistency Validator.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="glass-card p-6 border-red-500/20 shadow-[0_0_15px_rgba(239,68,68,0.1)]">
          <div className="flex justify-between items-center mb-2">
            <h3 className="text-gray-400 text-sm">Flagged Profiles</h3>
            <AlertTriangle className="h-4 w-4 text-red-500" />
          </div>
          <p className="text-3xl font-bold text-white">412</p>
          <p className="text-xs text-gray-500 mt-2">Out of 100,000 scanned</p>
        </div>
        <div className="glass-card p-6 border-white/5">
          <div className="flex justify-between items-center mb-2">
            <h3 className="text-gray-400 text-sm">Timeline Conflicts</h3>
            <Clock className="h-4 w-4 text-orange-400" />
          </div>
          <p className="text-3xl font-bold text-white">156</p>
        </div>
        <div className="glass-card p-6 border-white/5">
          <div className="flex justify-between items-center mb-2">
            <h3 className="text-gray-400 text-sm">Keyword Stuffing</h3>
            <Activity className="h-4 w-4 text-accent" />
          </div>
          <p className="text-3xl font-bold text-white">256</p>
        </div>
      </div>

      <div className="glass-card border-white/5 overflow-hidden">
        <div className="p-4 border-b border-white/5 flex items-center gap-2 bg-red-500/5">
          <Info className="h-4 w-4 text-red-400" />
          <span className="text-sm font-medium text-red-200">These profiles have received a 50%+ penalty to their final hybrid score.</span>
        </div>
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-white/5 border-b border-white/10 text-sm font-semibold text-gray-300">
              <th className="p-4">Candidate ID</th>
              <th className="p-4">Flag Type</th>
              <th className="p-4">Severity</th>
              <th className="p-4">Explanation</th>
              <th className="p-4 text-right">Final Score</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {frauds.map((fraud, i) => (
              <motion.tr 
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
                key={fraud.id} 
                className="hover:bg-white/[0.02] transition-colors"
              >
                <td className="p-4 font-mono text-sm text-gray-200">{fraud.id}</td>
                <td className="p-4 text-sm font-medium">{fraud.type}</td>
                <td className="p-4">
                  <span className={`px-2 py-1 rounded-full text-xs font-bold ${
                    fraud.severity === 'High' ? 'bg-red-500/20 text-red-500 border border-red-500/30' : 'bg-orange-500/20 text-orange-400 border border-orange-500/30'
                  }`}>
                    {fraud.severity}
                  </span>
                </td>
                <td className="p-4 text-sm text-gray-400 max-w-md truncate" title={fraud.desc}>{fraud.desc}</td>
                <td className="p-4 text-right font-mono text-red-400">{fraud.score.toFixed(4)}</td>
              </motion.tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
