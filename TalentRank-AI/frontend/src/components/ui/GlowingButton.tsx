"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import { ReactNode } from "react";

interface GlowingButtonProps {
  href: string;
  children: ReactNode;
  variant?: "primary" | "secondary";
  className?: string;
  icon?: ReactNode;
}

export default function GlowingButton({ href, children, variant = "primary", className = "", icon }: GlowingButtonProps) {
  const isPrimary = variant === "primary";
  
  return (
    <Link href={href}>
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        className={`
          relative group overflow-hidden rounded-xl px-8 py-4 font-bold text-lg
          flex items-center gap-2 transition-all duration-300
          ${isPrimary 
            ? "bg-primary text-white glow-primary hover:bg-blue-400" 
            : "bg-white/5 text-white border border-white/10 hover:bg-white/10 glassmorphism"}
          ${className}
        `}
      >
        <span className="relative z-10 flex items-center gap-2">
          {icon}
          {children}
        </span>
        
        {/* Shine effect */}
        {isPrimary && (
          <div className="absolute inset-0 -translate-x-full group-hover:animate-[shimmer_1.5s_infinite] bg-gradient-to-r from-transparent via-white/20 to-transparent" />
        )}
      </motion.button>
    </Link>
  );
}
