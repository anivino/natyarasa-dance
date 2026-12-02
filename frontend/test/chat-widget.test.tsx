import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ChatWidget } from "@/components/chat-widget";

function json(status: number, body: unknown) {
  return new Response(JSON.stringify(body), { status });
}

function assistantSwitchedOn(onAsk: (messages: { role: string; content: string }[]) => Response) {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (_input, init) =>
    init?.method === "POST"
      ? onAsk(JSON.parse(String(init.body)).messages)
      : json(200, { enabled: true }),
  );
}

describe("chat widget", () => {
  it("stays hidden while the assistant is switched off", async () => {
    const fetchMock = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation(async () => json(200, { enabled: false }));

    render(<ChatWidget />);

    await waitFor(() => expect(fetchMock).toHaveBeenCalledWith("/api/chat", expect.anything()));
    expect(screen.queryByRole("button", { name: /ask a question/i })).toBeNull();
  });

  it("answers questions and sends the conversation so far", async () => {
    const fetchMock = assistantSwitchedOn((messages) =>
      json(200, {
        reply: messages.length === 1 ? "We teach Bharatanatyam and Kathak." : "Three terms a year.",
      }),
    );
    const user = userEvent.setup();
    render(<ChatWidget />);

    await user.click(await screen.findByRole("button", { name: /ask a question/i }));
    expect(screen.getByText(/don't share personal details/i)).toBeInTheDocument();
    const box = screen.getByLabelText(/your question/i);
    await user.type(box, "What do you teach?{Enter}");

    expect(await screen.findByText("We teach Bharatanatyam and Kathak.")).toBeInTheDocument();
    expect(box).toHaveValue("");
    await user.type(box, "How many terms?{Enter}");
    expect(await screen.findByText("Three terms a year.")).toBeInTheDocument();
    const lastAsk = fetchMock.mock.calls.filter(([, init]) => init?.method === "POST").at(-1);
    expect(JSON.parse(String(lastAsk?.[1]?.body)).messages).toEqual([
      { role: "user", content: "What do you teach?" },
      { role: "assistant", content: "We teach Bharatanatyam and Kathak." },
      { role: "user", content: "How many terms?" },
    ]);
  });

  it("explains why when the assistant cannot answer", async () => {
    assistantSwitchedOn(() =>
      json(429, { detail: { error: { message: "You've reached the chat limit for now." } } }),
    );
    const user = userEvent.setup();
    render(<ChatWidget />);

    await user.click(await screen.findByRole("button", { name: /ask a question/i }));
    await user.type(screen.getByLabelText(/your question/i), "Hello{Enter}");

    expect(await screen.findByText(/reached the chat limit for now/i)).toBeInTheDocument();
  });

  it("closes with Escape and puts focus back on the button", async () => {
    assistantSwitchedOn(() => json(200, { reply: "Hello" }));
    const user = userEvent.setup();
    render(<ChatWidget />);
    const opener = await screen.findByRole("button", { name: /ask a question/i });

    await user.click(opener);
    expect(screen.getByLabelText(/your question/i)).toHaveFocus();
    await user.keyboard("{Escape}");

    expect(screen.queryByLabelText(/your question/i)).toBeNull();
    expect(opener).toHaveFocus();
  });
});
