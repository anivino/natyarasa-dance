import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./styles.css";

export const metadata: Metadata = {
  title: "Natyarasa School Of Arts - Anisha Sundaram",
  description:
    "Classicial Indian Dance Academy for Bharatanatyam and Kathak by Anisha Sundaram.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
