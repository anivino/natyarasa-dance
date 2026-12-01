// shortcut: numbers without a country code are assumed to be UK numbers; add a
// country setting if the school ever has many families abroad.
export function whatsAppNumber(raw: string): string {
  const trimmed = raw.trim();
  let digits = trimmed.replace(/\D/g, "");
  if (!digits) return "";
  if (digits.startsWith("00")) digits = digits.slice(2);
  else if (!trimmed.startsWith("+") && digits.startsWith("0")) digits = `44${digits.slice(1)}`;
  // UK numbers never keep the trunk 0 after the country code, e.g. "+44 (0)7700".
  if (digits.startsWith("440")) digits = `44${digits.slice(3)}`;
  return digits;
}

const statusLabels: Record<string, string> = {
  cancelled: "Cancelled",
  failed: "Failed",
  pending_provider: "Not sent (manual)",
  ready_to_send: "Waiting to send",
  sent: "Sent",
};

export function reminderStatusLabel(status: string): string {
  return statusLabels[status] ?? status;
}
