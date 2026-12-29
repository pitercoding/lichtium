import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Self-contained server, used only by the Docker image.
  output: process.env.NEXT_OUTPUT === "standalone" ? "standalone" : undefined,
  // Stop `next dev` and `next build` from generating AGENTS.md (two blocks).
  agentRules: false,
  experimental: {
    agentUpgrade: false,
  },
};

export default nextConfig;
