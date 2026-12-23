import type { Metadata } from "next";

import { TopBar } from "@/components/app/top-bar";
import { Toaster } from "@/components/ui/sonner";

import { Providers } from "./providers";

import "./globals.css";

export const metadata: Metadata = {
  title: "Fiscal Bridge BR",
  description: "Dados coletados, dicionário e divergências de códigos do mapeamento PCASP → GFS.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  // suppressHydrationWarning: next-themes sets the theme class on <html> before hydration.
  return (
    <html lang="pt-BR" suppressHydrationWarning>
      <body className="font-sans antialiased">
        <Providers>
          <TopBar />
          <main className="mx-auto flex w-full max-w-screen-2xl flex-col gap-6 p-6">
            {children}
          </main>
          <Toaster richColors position="top-right" />
        </Providers>
      </body>
    </html>
  );
}
