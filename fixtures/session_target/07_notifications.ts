export function notifyAll(userIds: string[], message: string): number {
  userIds.map(userId => {
    console.log(`notify ${userId}: ${message}`);
  });
  return userIds.length;
}
