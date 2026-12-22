import type { Metadata } from "next";
import { Geist_Mono, Inter, Space_Grotesk } from "next/font/google";
import { WorkspaceProvider } from "@/lib/workspace-context";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  weight: ["400", "500", "600", "700"],
});

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-space-grotesk",
  weight: ["500", "600", "700"],
});

const geistMono = Geist_Mono({
  subsets: ["latin"],
  variable: "--font-geist-mono",
});

export const metadata: Metadata = {
  title: "WorkGrid — Bento HR & Attendance Workspace",
  description:
    "Modern Bento-grid employee attendance, leave pipeline, calendar, and admin dashboard.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${inter.variable} ${spaceGrotesk.variable} ${geistMono.variable}`}
    >
      <body className="min-h-screen bg-[#f3f2ef] font-sans text-[#1b1a18] antialiased selection:bg-[#ff7a29]/30 selection:text-[#1b1a18]">
        <WorkspaceProvider>{children}</WorkspaceProvider>
      </body>
    </html>
  );
}
