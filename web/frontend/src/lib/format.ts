const INTEGER = new Intl.NumberFormat("pt-BR");
const BRL = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const PERCENT = new Intl.NumberFormat("pt-BR", {
  style: "percent",
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});
const ONE_DECIMAL = new Intl.NumberFormat("pt-BR", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

export const formatInteger = (n: number) => INTEGER.format(n);
export const formatBRL = (n: number) => BRL.format(n);
/** A share too small for one decimal place is not shown as zero. */
export const formatPercent = (share: number) =>
  share !== 0 && Math.abs(share) < 0.0005 ? "< 0,1%" : PERCENT.format(share);

/** R$ 144,0 bi; R$ 2,3 mi; R$ 9.163,68. */
export function formatBRLShort(n: number): string {
  const size = Math.abs(n);
  const sign = n < 0 ? "-" : "";
  if (size >= 1e9) return `${sign}R$ ${ONE_DECIMAL.format(size / 1e9)} bi`;
  if (size >= 1e6) return `${sign}R$ ${ONE_DECIMAL.format(size / 1e6)} mi`;
  return BRL.format(n);
}

export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

/** "2023–2025" for consecutive years, "2021, 2023" otherwise. */
export function formatYears(years: number[]): string {
  if (years.length === 0) return "";
  const first = years[0];
  const last = years[years.length - 1];
  if (years.length > 1 && last - first === years.length - 1) return `${first}–${last}`;
  return years.join(", ");
}

export const KIND = { revenue: "Receita", expenditure: "Despesa", account: "Conta" } as const;
