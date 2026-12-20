import { NextRequest } from "next/server";

const backendBaseUrl =
  process.env.NATYARASA_FRONTEND_API_BASE_URL ?? "http://127.0.0.1:8000";

type RouteContext = {
  params: Promise<{
    path: string[];
  }>;
};

export async function GET(request: NextRequest, context: RouteContext) {
  return proxyRequest(request, context);
}

export async function POST(request: NextRequest, context: RouteContext) {
  return proxyRequest(request, context);
}

export async function PATCH(request: NextRequest, context: RouteContext) {
  return proxyRequest(request, context);
}

async function proxyRequest(request: NextRequest, context: RouteContext) {
  if (process.env.NEXT_PUBLIC_EMAIL_ONLY === "true") {
    return Response.json({ detail: "School API unavailable" }, { status: 503 });
  }
  const { path } = await context.params;
  const targetUrl = buildTargetUrl(request, path);
  const headers = buildForwardHeaders(request);
  const body = request.method === "GET" ? undefined : await request.arrayBuffer();

  const response = await fetch(targetUrl, {
    body,
    cache: "no-store",
    headers,
    method: request.method,
    redirect: "manual",
  }).catch(() => null);
  if (!response) {
    return Response.json({ detail: "School API unavailable" }, { status: 503 });
  }

  return new Response(response.body, {
    headers: response.headers,
    status: response.status,
    statusText: response.statusText,
  });
}

function buildTargetUrl(request: NextRequest, path: string[]) {
  const targetUrl = new URL(`/api/${path.join("/")}`, backendBaseUrl);
  request.nextUrl.searchParams.forEach((value, key) => {
    targetUrl.searchParams.append(key, value);
  });
  return targetUrl;
}

function buildForwardHeaders(request: NextRequest) {
  const headers = new Headers(request.headers);
  headers.delete("host");
  headers.delete("connection");
  headers.delete("content-length");
  headers.delete("transfer-encoding");
  return headers;
}
