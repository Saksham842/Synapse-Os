import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-mono" });

export const metadata: Metadata = {
  title: "SynapseOS v4.3 — Operator Console",
  description: "Back Office Finance-Ops Reconciliation (Human-Assisted)",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" data-type="software" className={`${inter.variable} ${mono.variable}`}>
      <body className="min-h-screen bg-[#0B0D12] font-sans text-[#E6EDF3] antialiased">{children}</body>
    </html>
  );
}
