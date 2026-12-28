import type { Metadata } from "next";
import { Archivo } from "next/font/google";
import "./globals.css";

// One family in two widths: wide for the question, narrow for the numbers on the score cards
const font = Archivo({ subsets: ["latin"], axes: ["wdth"], variable: "--font" });

export const metadata: Metadata = {
  title: "Interview Coach",
  description: "A mock interview that grades your answers and asks follow-ups.",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={font.variable}>
      <body>{children}</body>
    </html>
  );
}
