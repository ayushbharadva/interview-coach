import type { NextConfig } from "next";

// The browser only talks to this web app. Everything under /api is passed on to our Python API.
const API = process.env.API_URL ?? "http://127.0.0.1:8002";

const config: NextConfig = {
  // Next.js stops a request after 30 quiet seconds. Waiting for Groq's limit can take longer
  experimental: { proxyTimeout: 5 * 60 * 1000 },
  rewrites: async () => [{ source: "/api/:path*", destination: `${API}/:path*` }],
};

export default config;
