import coreWebVitals from "eslint-config-next/core-web-vitals";

const config = [
  ...coreWebVitals,
  { ignores: [".next/**", "public/generated/**", "next-env.d.ts"] },
];

export default config;
