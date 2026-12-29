import type { Metadata, Viewport } from "next";
import { Geist, Newsreader } from "next/font/google";

import Header from "@/components/Header";

import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

// Serif designed for reading news on screen; used in headlines.
const newsreader = Newsreader({
  variable: "--font-newsreader",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Lichtium",
  description:
    "Tech news collected from RSS, with AI-generated summaries, key points and categories.",
};

export const viewport: Viewport = {
  themeColor: "#0f1115",
  colorScheme: "dark",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${newsreader.variable}`}
    >
      <body>
        <Header />

        {children}
      </body>
    </html>
  );
}