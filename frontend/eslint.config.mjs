import coreWebVitals from "eslint-config-next/core-web-vitals";

const config = [
  ...coreWebVitals,
  { ignores: [".open-next/**", ".wrangler/**", ".next/**", "public/generated/**", "next-env.d.ts"] },
];

export default config;
