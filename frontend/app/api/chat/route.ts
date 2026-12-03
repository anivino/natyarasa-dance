// Website chat assistant. Takes precedence over the /api/[...path] proxy for /api/chat only.
import { askClaude, parseConversation, takeChatTurn } from "@/lib/chat";
import { siteContent } from "@/lib/site-content";

export const dynamic = "force-dynamic";

const otherWays = `Please use the enquiry form on this page, or email ${siteContent.contact.email}.`;

function failure(status: number, message: string, headers?: HeadersInit) {
  return Response.json({ detail: { error: { message } } }, { status, headers });
}

export function GET() {
  return Response.json({ enabled: Boolean(process.env.ANTHROPIC_API_KEY) });
}

export async function POST(request: Request) {
  const apiKey = process.env.ANTHROPIC_API_KEY;
  if (!apiKey) return failure(503, `The chat assistant isn't available right now. ${otherWays}`);

  const body = await request.json().catch(() => null);
  const messages = parseConversation(body?.messages);
  if (!messages) return failure(400, "Sorry, I couldn't read that message. Please try again.");

  // Cloudflare names the visitor; without it (local development) everyone shares one limit.
  const wait = takeChatTurn(request.headers.get("cf-connecting-ip") ?? "unknown");
  if (wait) {
    return failure(429, `You've reached the chat limit for now. ${otherWays}`, {
      "Retry-After": String(wait),
    });
  }

  const reply = await askClaude(apiKey, messages);
  // 503, not 502: Cloudflare replaces 502 and 504 with its own page, hiding this message.
  if (!reply) return failure(503, `Sorry, I can't answer right now. ${otherWays}`);
  return Response.json({ reply });
}
