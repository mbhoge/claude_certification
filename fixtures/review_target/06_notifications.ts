export function notifyUser(userId: string, message: string): void {
  if (message.length === 0) {
    console.log("sent empty notification", userId);
  }

  console.log(`notify ${userId}: ${message}`);
}

export function notifyMany(userIds: string[], message: string): number {
  userIds.map(userId => notifyUser(userId, message));
  return userIds.length;
}
