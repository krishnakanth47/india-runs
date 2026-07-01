import AnimatedBackground from "@/components/ui/AnimatedBackground";
import Hero from "@/components/home/Hero";
import About from "@/components/home/About";
import Features from "@/components/home/Features";
import Architecture from "@/components/home/Architecture";

export default function Home() {
  return (
    <div className="relative min-h-screen">
      <AnimatedBackground />
      <Hero />
      <About />
      <Features />
      <Architecture />
    </div>
  );
}
