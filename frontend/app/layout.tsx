import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Transformer Markt",
  description: "Football transfer news summarized by AI",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
