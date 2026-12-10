export function parseCount(value: string): number {
  const parsed = Number.parseInt(value, 10);
  if (Number.isNaN(parsed)) {
    return 0;
  }
  return parsed;
}

export function formatPercent(value: number): string {
  return `${value * 100}%`;
}
