import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SynapseOS | Game-Theoretic Resource Allocator & Swarm Trust Layer",
  description:
    "Autonomous Queen-Agent CPU Allocation via Nash Bargaining Solution and P2P Reputation Trust Verification.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark h-full antialiased">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Marcellus&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="min-h-full flex flex-col bg-[#20242D] text-[#E9E4D6]">
        {children}
      </body>
    </html>
  );
}
