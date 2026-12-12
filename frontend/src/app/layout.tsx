import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SynapseOS v4.3 — Operator Console",
  description: "Back Office Finance-Ops Reconciliation (Human-Assisted)",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-[#0B0D12] text-[#E6EDF3] antialiased">{children}</body>
    </html>
  );
}
