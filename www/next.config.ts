import type { NextConfig } from "next";
import { site } from "./site.config";

const config: NextConfig = {
  basePath: site.basePath,
  output: "export",
  trailingSlash: false,
  images: { unoptimized: true },
  agentRules: false,
};

export default config;
