export function cleanUsername(text: string): string {
  return text.trim();
}

export function isValidUsername(text: string): boolean {
  return /^[A-Za-z0-9_-]{2,16}$/.test(text);
}
