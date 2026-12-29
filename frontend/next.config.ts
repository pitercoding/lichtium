import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Stop `next dev` and `next build` from generating AGENTS.md (two blocks).
  agentRules: false,
  experimental: {
    agentUpgrade: false,
  },
};

export default nextConfig;
