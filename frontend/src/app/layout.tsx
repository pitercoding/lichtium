import type { Metadata, Viewport } from "next";
import { Geist, Newsreader } from "next/font/google";

import Footer from "@/components/Footer";
import Header from "@/components/Header";
import { SITE_DESCRIPTION, SITE_NAME, SITE_URL } from "@/lib/site";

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

const title = `${SITE_NAME} — Tech news summarized by AI`;

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: title,
    template: `%s | ${SITE_NAME}`,
  },
  description: SITE_DESCRIPTION,
  openGraph: {
    type: "website",
    siteName: SITE_NAME,
    title,
    description: SITE_DESCRIPTION,
  },
  twitter: {
    card: "summary_large_image",
  },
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
        <a className="skip-link" href="#main">
          Skip to content
        </a>

        <Header />

        {children}

        <Footer />
      </body>
    </html>
  );
}