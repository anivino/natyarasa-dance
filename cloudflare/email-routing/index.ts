const destinationAddress = "enquiries.natyarasa@outlook.com";
const allowedRecipients = new Set(["info@natyarasa.co.uk"]);

type EmailService = {
  send: (message: {
    from: string;
    to: string;
    subject: string;
    text: string;
  }) => Promise<void>;
};

type Env = {
  SEND_EMAIL: EmailService;
};

function normalizeAddress(value: string): string {
  return value.trim().toLowerCase();
}

export default {
  async email(message: ForwardableEmailMessage, env: Env) {
    const recipient = normalizeAddress(message.to);
    if (!allowedRecipients.has(recipient)) {
      message.setReject(
        "This address is not configured for Natyarasa email routing.",
      );
      return;
    }

    await env.SEND_EMAIL.send({
      from: recipient,
      to: destinationAddress,
      subject: `Email received for ${recipient}`,
      text: [
        `A new email was received for ${recipient}.`,
        "",
        `From: ${message.from}`,
        `To: ${message.to}`,
        "",
        "This notification was sent by the Natyarasa Cloudflare Email Worker.",
      ].join("\n"),
    });
  },
};
