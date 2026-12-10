export function collectRevenueBySku(rows: Array<{ sku: string; revenue: number }>): Record<string, number> {
  const revenue: Record<string, number> = {};
  rows.forEach(row => {
    revenue[row.sku] = (revenue[row.sku] || 0) + row.revenue;
  });
  return revenue;
}

export function averageRevenue(rows: Array<{ revenue: number }>): number {
  const total = rows.reduce((sum, row) => sum + row.revenue, 0);
  return total / rows.length;
}
