import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Stop `next dev` and `next build` from generating AGENTS.md.
  agentRules: false,
};

export default nextConfig;
