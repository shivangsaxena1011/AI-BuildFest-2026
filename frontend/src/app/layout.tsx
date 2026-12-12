import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "JobShield AI — Fraudulent Job & Internship Detector",
  description: "AI BuildFest 2026 (PS 01): Trained ML model + explainable recruitment fraud detection.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
