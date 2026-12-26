"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { ThemeToggle } from "@/components/app/theme-toggle";
import { cn } from "@/lib/utils";

const PAGES = [
  { href: "/painel", label: "Painel" },
  { href: "/dicionario", label: "Dicionário de dados" },
  { href: "/divergencias", label: "Divergências" },
  { href: "/anotacao", label: "Anotação" },
];

export function TopBar() {
  const pathname = usePathname();
  return (
    <header>
      <div className="flex min-h-16 flex-wrap items-center justify-between gap-x-8 gap-y-2 bg-[var(--brand-dark)] px-6 py-3 text-white">
        <div className="flex flex-wrap items-center gap-x-8 gap-y-2">
          <Link href="/painel" className="text-lg font-bold tracking-tight whitespace-nowrap">
            Fiscal Bridge BR
          </Link>
          <nav className="flex flex-wrap items-center gap-2 text-sm font-medium">
            {PAGES.map((p) => {
              const active = pathname.startsWith(p.href);
              return (
                <Link
                  key={p.href}
                  href={p.href}
                  aria-current={active ? "page" : undefined}
                  className={cn(
                    "rounded-md px-3 py-1.5 transition-colors",
                    active ? "bg-white/15" : "text-white/75 hover:bg-white/10 hover:text-white",
                  )}
                >
                  {p.label}
                </Link>
              );
            })}
          </nav>
        </div>
        <ThemeToggle />
      </div>
      <div className="h-1 bg-[var(--brand-accent)]" />
    </header>
  );
}
