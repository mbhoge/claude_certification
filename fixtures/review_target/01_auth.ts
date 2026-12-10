export function collectAdminIds(users: Array<{ id: string; role: string }>): string[] {
  const ids: string[] = [];
  users.forEach(user => {
    if (user.role = "admin") {
      ids.push(user.id);
    }
  });
  return ids;
}

export function requireToken(token?: string): string {
  return token!.trim();
}
