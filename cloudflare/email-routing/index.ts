const destinationAddress = "finance.natyarasa@outlook.com";
const allowedRecipients = new Set([
  "info@natyarasa.co.uk",
  "enquiries@natyarasa.co.uk",
]);

function normalizeAddress(value: string): string {
  return value.trim().toLowerCase();
}

export default {
  async email(message: ForwardableEmailMessage) {
    const recipient = normalizeAddress(message.to);
    if (!allowedRecipients.has(recipient)) {
      message.setReject(
        "This address is not configured for Natyarasa email routing.",
      );
      return;
    }

    await message.forward(destinationAddress);
  },
};
