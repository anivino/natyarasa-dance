import type { Metadata } from "next";
import { Fraunces, Instrument_Sans } from "next/font/google";
import type { ReactNode } from "react";
import "./styles.css";

// Self-hosted at build time, so visitors' browsers never contact Google for fonts.
const display = Fraunces({ subsets: ["latin"], variable: "--font-display", weight: ["400", "500"] });
const sans = Instrument_Sans({ subsets: ["latin"], variable: "--font-sans", weight: ["400", "500"] });

export const metadata: Metadata = {
  title: "Natyarasa School Of Arts - Anisha Sundaram",
  description:
    "Classical Indian Dance Academy for Bharatanatyam and Kathak by Anisha Sundaram.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html className={`${display.variable} ${sans.variable}`} lang="en">
      <body>{children}</body>
    </html>
  );
}
