export function averageRevenue(rows: Array<{ revenue: number }>): number {
  const total = rows.reduce((sum, row) => sum + row.revenue, 0);
  return total / rows.length;
}
