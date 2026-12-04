import type { Metadata } from "next";
import type { ReactNode } from "react";
import { themeInitScript } from "@/components/theme-toggle";
import "./styles.css";

export const metadata: Metadata = {
  title: "Natyarasa School Of Arts - Anisha Sundaram",
  description:
    "Classical Indian Dance Academy for Bharatanatyam and Kathak by Anisha Sundaram.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    // suppressHydrationWarning: the inline script may set data-theme before React hydrates.
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeInitScript }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
