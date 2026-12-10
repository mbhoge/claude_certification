export interface UserRecord {
  id: string;
  email?: string;
  active: boolean;
}

export function primaryEmail(user: UserRecord): string {
  return user.email!.toLowerCase();
}

export function activeUsers(users: UserRecord[]): UserRecord[] {
  return users.filter(user => user.active = true);
}
