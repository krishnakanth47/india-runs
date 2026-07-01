"use client";

import { motion } from "framer-motion";
import { Search, Filter, ChevronRight, UserCircle, Briefcase, GraduationCap } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

export default function Candidates() {
  const [search, setSearch] = useState("");

  // Dummy data representing the top candidates
  const candidates = [
    { id: "CAND_0005538", rank: 1, score: 0.7898, role: "Senior AI Engineer", exp: "8.5 yrs", sem: "92%", beh: "88%", match: "Excellent" },
    { id: "CAND_0066309", rank: 2, score: 0.7425, role: "AI/ML Lead", exp: "7.0 yrs", sem: "89%", beh: "85%", match: "Strong" },
    { id: "CAND_0089381", rank: 3, score: 0.7204, role: "Machine Learning Engineer", exp: "6.2 yrs", sem: "85%", beh: "90%", match: "Strong" },
    { id: "CAND_0089249", rank: 4, score: 0.7198, role: "Senior Data Scientist", exp: "9.1 yrs", sem: "88%", beh: "82%", match: "Strong" },
    { id: "CAND_0080315", rank: 5, score: 0.7190, role: "AI Researcher", exp: "5.5 yrs", sem: "90%", beh: "80%", match: "Strong" },
    { id: "CAND_0018246", rank: 6, score: 0.7189, role: "Deep Learning Engineer", exp: "6.8 yrs", sem: "86%", beh: "84%", match: "Strong" },
  ];

  return (
    <div className="pt-24 pb-12 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8 gap-4">
        <div>
          <h1 className="text-3xl font-bold">Top-100 <span className="text-gradient">Ranked Candidates</span></h1>
          <p className="text-gray-400 mt-1">Filtered from 100,000 profiles using Hybrid AI.</p>
        </div>
        
        <div className="flex items-center gap-3 w-full md:w-auto">
          <div className="relative w-full md:w-64">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input 
              type="text" 
              placeholder="Search ID or Role..." 
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full bg-white/5 border border-white/10 rounded-lg pl-10 pr-4 py-2 text-sm focus:outline-none focus:border-primary/50 transition-colors"
            />
          </div>
          <button className="bg-white/5 border border-white/10 rounded-lg p-2 hover:bg-white/10 transition-colors flex items-center justify-center">
            <Filter className="h-4 w-4 text-gray-300" />
          </button>
        </div>
      </div>

      <div className="glass-card border-white/5 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-white/5 border-b border-white/10 text-sm font-semibold text-gray-300">
                <th className="p-4">Rank</th>
                <th className="p-4">Candidate ID</th>
                <th className="p-4">Final Score</th>
                <th className="p-4">Current Role</th>
                <th className="p-4">Experience</th>
                <th className="p-4">Semantic</th>
                <th className="p-4">Status</th>
                <th className="p-4"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {candidates.map((cand, i) => (
                <motion.tr 
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.05 }}
                  key={cand.id} 
                  className="hover:bg-white/[0.02] transition-colors group cursor-pointer"
                >
                  <td className="p-4">
                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center font-bold ${
                      cand.rank === 1 ? "bg-yellow-500/20 text-yellow-500 border border-yellow-500/50" : 
                      cand.rank === 2 ? "bg-gray-300/20 text-gray-300 border border-gray-300/50" :
                      cand.rank === 3 ? "bg-amber-700/20 text-amber-500 border border-amber-700/50" :
                      "bg-white/5 text-gray-400"
                    }`}>
                      #{cand.rank}
                    </div>
                  </td>
                  <td className="p-4 font-mono text-sm text-gray-200 flex items-center gap-2">
                    <UserCircle className="h-5 w-5 text-gray-500" />
                    {cand.id}
                  </td>
                  <td className="p-4">
                    <div className="flex items-center gap-2">
                      <span className="font-bold text-primary">{cand.score.toFixed(4)}</span>
                      <div className="w-16 h-1.5 bg-white/10 rounded-full overflow-hidden">
                        <div className="h-full bg-primary" style={{ width: `${cand.score * 100}%` }}></div>
                      </div>
                    </div>
                  </td>
                  <td className="p-4 text-sm text-gray-300">
                    <div className="flex items-center gap-1">
                      <Briefcase className="h-3 w-3 text-gray-500" />
                      {cand.role}
                    </div>
                  </td>
                  <td className="p-4 text-sm text-gray-400">{cand.exp}</td>
                  <td className="p-4 text-sm text-secondary font-medium">{cand.sem}</td>
                  <td className="p-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium border ${
                      cand.match === 'Excellent' ? 'bg-success/10 text-success border-success/30' : 'bg-primary/10 text-primary border-primary/30'
                    }`}>
                      {cand.match} Match
                    </span>
                  </td>
                  <td className="p-4 text-right">
                    <Link href={`/candidates/${cand.id}`}>
                      <button className="p-2 rounded-lg bg-white/5 hover:bg-primary hover:text-white transition-all text-gray-400 opacity-0 group-hover:opacity-100">
                        <ChevronRight className="h-4 w-4" />
                      </button>
                    </Link>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="p-4 border-t border-white/5 text-center text-sm text-gray-500 hover:text-white cursor-pointer transition-colors">
          View All 100 Candidates
        </div>
      </div>
    </div>
  );
}
