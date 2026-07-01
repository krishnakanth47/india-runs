"use client";

import { motion } from "framer-motion";
import { ArrowLeft, Brain, Briefcase, CheckCircle, GraduationCap, Star, ShieldAlert, Award, FileText } from "lucide-react";
import Link from "next/link";
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, Tooltip } from "recharts";
import { use } from "react";

const radarData = [
  { subject: 'Semantic Match', A: 92, fullMark: 100 },
  { subject: 'Career Trajectory', A: 85, fullMark: 100 },
  { subject: 'Experience Level', A: 90, fullMark: 100 },
  { subject: 'Behavioral', A: 88, fullMark: 100 },
  { subject: 'Education', A: 75, fullMark: 100 },
  { subject: 'Consistency', A: 95, fullMark: 100 },
];

export default function CandidateProfile({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  
  return (
    <div className="pt-24 pb-12 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <Link href="/candidates" className="inline-flex items-center gap-2 text-sm text-gray-400 hover:text-white mb-6 transition-colors">
        <ArrowLeft className="h-4 w-4" /> Back to Ranking
      </Link>
      
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end mb-8 gap-4">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <h1 className="text-3xl font-bold font-mono">{resolvedParams.id}</h1>
            <span className="px-3 py-1 rounded-full text-xs font-bold bg-yellow-500/20 text-yellow-500 border border-yellow-500/50">
              Rank #1
            </span>
            <span className="px-3 py-1 rounded-full text-xs font-bold bg-success/10 text-success border border-success/30">
              Score: 0.7898
            </span>
          </div>
          <p className="text-xl text-gray-300">Senior AI Engineer</p>
        </div>
        <div className="flex gap-3">
          <button className="px-4 py-2 bg-white/5 border border-white/10 rounded-lg hover:bg-white/10 transition-colors flex items-center gap-2 text-sm font-medium">
            <FileText className="h-4 w-4" /> View Original JSON
          </button>
          <button className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-blue-600 transition-colors shadow-[0_0_15px_rgba(59,130,246,0.5)] font-medium text-sm">
            Shortlist Candidate
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left Column - Explainable AI */}
        <div className="lg:col-span-2 space-y-6">
          <div className="glass-card p-6 border-white/5 relative overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-primary/10 rounded-full blur-2xl pointer-events-none" />
            <h3 className="font-bold flex items-center gap-2 text-lg mb-6">
              <Brain className="h-5 w-5 text-primary" /> Explainable AI Summary
            </h3>
            
            <div className="p-4 bg-white/5 border border-primary/20 rounded-lg mb-6 shadow-inner">
              <p className="text-gray-200 leading-relaxed font-medium">
                "Excellent semantic match with Job Description: Senior AI Engineer — Founding Team role requiring Python, TensorFlow, and Docker expertise. High career progression detected. Experience exactly matches requested timeline."
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-4 bg-white/[0.02] border border-white/5 rounded-lg">
                <h4 className="text-sm font-bold text-success mb-3 flex items-center gap-2"><CheckCircle className="h-4 w-4" /> Positive Factors</h4>
                <ul className="space-y-2 text-sm text-gray-400">
                  <li className="flex items-start gap-2"><span className="text-success mt-1">•</span> Strong Semantic Vector Score (0.8308)</li>
                  <li className="flex items-start gap-2"><span className="text-success mt-1">•</span> Upward career trajectory (Junior &rarr; Mid &rarr; Senior)</li>
                  <li className="flex items-start gap-2"><span className="text-success mt-1">•</span> Leadership traits found in summary text</li>
                </ul>
              </div>
              <div className="p-4 bg-white/[0.02] border border-white/5 rounded-lg">
                <h4 className="text-sm font-bold text-yellow-500 mb-3 flex items-center gap-2"><ShieldAlert className="h-4 w-4" /> Minor Flags</h4>
                <ul className="space-y-2 text-sm text-gray-400">
                  <li className="flex items-start gap-2"><span className="text-yellow-500 mt-1">•</span> No advanced tech certifications detected</li>
                  <li className="flex items-start gap-2"><span className="text-yellow-500 mt-1">•</span> Education is relevant but not Ivy League</li>
                </ul>
              </div>
            </div>
          </div>

          <div className="glass-card p-6 border-white/5">
            <h3 className="font-bold flex items-center gap-2 text-lg mb-6">
              <Briefcase className="h-5 w-5 text-secondary" /> Career Intelligence Timeline
            </h3>
            <div className="relative border-l border-white/10 ml-3 space-y-8 py-2">
              {[
                { title: "Senior AI Engineer", company: "TechCorp", date: "2021 - Present", desc: "Led a team of 5 in developing LLM architectures." },
                { title: "Machine Learning Engineer", company: "DataSys", date: "2018 - 2021", desc: "Implemented predictive models using TensorFlow." },
                { title: "Junior Python Developer", company: "StartupX", date: "2016 - 2018", desc: "Built backend APIs and data pipelines." }
              ].map((job, i) => (
                <div key={i} className="relative pl-8">
                  <div className="absolute -left-[5px] top-1.5 h-2.5 w-2.5 rounded-full bg-secondary ring-4 ring-bg-darker" />
                  <div className="font-bold text-white">{job.title}</div>
                  <div className="text-sm text-primary mb-2">{job.company} <span className="text-gray-500 ml-2">{job.date}</span></div>
                  <p className="text-sm text-gray-400">{job.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right Column - Metrics */}
        <div className="lg:col-span-1 space-y-6">
          <div className="glass-card p-6 border-white/5">
            <h3 className="font-bold flex items-center gap-2 mb-4 text-center justify-center">
              <Star className="h-5 w-5 text-accent" /> Intelligence Radar
            </h3>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart cx="50%" cy="50%" outerRadius="70%" data={radarData}>
                  <PolarGrid stroke="rgba(255,255,255,0.1)" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: 'rgba(255,255,255,0.6)', fontSize: 10 }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} tick={false} axisLine={false} />
                  <Radar name="Candidate" dataKey="A" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.4} />
                  <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: 'rgba(255,255,255,0.1)' }} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="glass-card p-6 border-white/5 space-y-4">
            <h3 className="font-bold flex items-center gap-2 mb-4">
              <Award className="h-5 w-5 text-yellow-500" /> Score Breakdown
            </h3>
            {[
              { label: "Semantic NLP", val: "0.8308", weight: "35%", color: "text-primary" },
              { label: "Career Progression", val: "0.9500", weight: "20%", color: "text-secondary" },
              { label: "Experience (8.5y)", val: "0.9800", weight: "15%", color: "text-blue-400" },
              { label: "Behavioral", val: "0.8000", weight: "15%", color: "text-accent" },
              { label: "Education", val: "0.5000", weight: "10%", color: "text-gray-400" },
              { label: "Consistency", val: "1.0000", weight: "5%", color: "text-success" },
            ].map((score, i) => (
              <div key={i} className="flex justify-between items-center text-sm border-b border-white/5 pb-2 last:border-0 last:pb-0">
                <span className="text-gray-300">{score.label}</span>
                <div className="flex flex-col items-end">
                  <span className={`font-mono font-bold ${score.color}`}>{score.val}</span>
                  <span className="text-[10px] text-gray-500">Weight: {score.weight}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

      </div>
    </div>
  );
}
