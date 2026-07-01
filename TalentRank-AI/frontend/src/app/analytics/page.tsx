"use client";

import { motion } from "framer-motion";
import { BarChart3, PieChart as PieChartIcon } from "lucide-react";
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  PieChart, Pie, Cell, LineChart, Line
} from "recharts";

export default function Analytics() {
  const expData = [
    { name: '0-2 Yrs', count: 15000 },
    { name: '3-5 Yrs', count: 42000 },
    { name: '6-8 Yrs', count: 28000 },
    { name: '9-12 Yrs', count: 12000 },
    { name: '13+ Yrs', count: 3000 },
  ];

  const skillData = [
    { name: 'Python', value: 85000 },
    { name: 'TensorFlow', value: 45000 },
    { name: 'PyTorch', value: 38000 },
    { name: 'Docker', value: 62000 },
    { name: 'AWS', value: 55000 },
  ];
  const COLORS = ['#3B82F6', '#8B5CF6', '#06B6D4', '#10B981', '#F59E0B'];

  const timeData = [
    { name: '0', memory: 400, cpu: 20 },
    { name: '2m', memory: 600, cpu: 80 },
    { name: '4m', memory: 1200, cpu: 100 },
    { name: '6m', memory: 1300, cpu: 95 },
    { name: '8m', memory: 1250, cpu: 90 },
    { name: '10m', memory: 1300, cpu: 98 },
    { name: '12m', memory: 400, cpu: 10 },
  ];

  return (
    <div className="pt-24 pb-12 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold flex items-center gap-3">
          <BarChart3 className="h-8 w-8 text-primary" />
          System <span className="text-gradient">Analytics</span>
        </h1>
        <p className="text-gray-400 mt-2">Visualizing 100,000 processed candidates and system performance.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        
        {/* Experience Chart */}
        <div className="glass-card p-6 border-white/5">
          <h3 className="font-bold mb-6 text-gray-200">Candidate Experience Distribution</h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={expData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="name" stroke="rgba(255,255,255,0.4)" fontSize={12} />
                <YAxis stroke="rgba(255,255,255,0.4)" fontSize={12} />
                <Tooltip cursor={{fill: 'rgba(255,255,255,0.05)'}} contentStyle={{ backgroundColor: '#111827', borderColor: 'rgba(255,255,255,0.1)' }} />
                <Bar dataKey="count" fill="#3B82F6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Skills Chart */}
        <div className="glass-card p-6 border-white/5">
          <h3 className="font-bold mb-6 text-gray-200 flex items-center gap-2">
            <PieChartIcon className="h-4 w-4" /> Top Skills Detected
          </h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={skillData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={90}
                  paddingAngle={5}
                  dataKey="value"
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                >
                  {skillData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: 'rgba(255,255,255,0.1)' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Performance Chart */}
      <div className="glass-card p-6 border-white/5">
        <h3 className="font-bold mb-6 text-gray-200">Pipeline Resource Utilization (100k Run)</h3>
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={timeData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="name" stroke="rgba(255,255,255,0.4)" fontSize={12} />
              <YAxis yAxisId="left" stroke="#8B5CF6" fontSize={12} />
              <YAxis yAxisId="right" orientation="right" stroke="#10B981" fontSize={12} />
              <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: 'rgba(255,255,255,0.1)' }} />
              <Line yAxisId="left" type="monotone" dataKey="memory" name="RAM (MB)" stroke="#8B5CF6" strokeWidth={2} dot={false} />
              <Line yAxisId="right" type="monotone" dataKey="cpu" name="CPU (%)" stroke="#10B981" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

    </div>
  );
}
