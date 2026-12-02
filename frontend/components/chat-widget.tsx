"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { MessageCircle, Send, X } from "lucide-react";
import { apiGet, apiPost, getApiErrorMessage } from "@/lib/api";

type Turn = { role: "user" | "assistant"; content: string };

const MAX_TURNS_SENT = 12; // the server accepts at most 12, starting with a question

export function ChatWidget() {
  const [enabled, setEnabled] = useState(false);
  const [open, setOpen] = useState(false);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [draft, setDraft] = useState("");
  const [error, setError] = useState("");
  const [waiting, setWaiting] = useState(false);
  const opener = useRef<HTMLButtonElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const log = useRef<HTMLDivElement>(null);

  useEffect(() => {
    apiGet<{ enabled: boolean }>("/chat").then(
      (status) => setEnabled(status.enabled),
      () => setEnabled(false),
    );
  }, []);

  useEffect(() => {
    if (open) input.current?.focus();
  }, [open]);

  useEffect(() => {
    log.current?.scrollTo?.({ top: log.current.scrollHeight });
  }, [turns, waiting, error]);

  function close() {
    setOpen(false);
    opener.current?.focus();
  }

  async function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const question = draft.trim();
    if (!question || waiting) return;
    const conversation: Turn[] = [...turns, { role: "user", content: question }];
    const recent = conversation.slice(-MAX_TURNS_SENT);
    if (recent[0].role === "assistant") recent.shift();
    setTurns(conversation);
    setDraft("");
    setError("");
    setWaiting(true);
    try {
      const { reply } = await apiPost<{ reply: string }>("/chat", { messages: recent });
      setTurns([...conversation, { role: "assistant", content: reply }]);
    } catch (caught) {
      setError(getApiErrorMessage(caught));
    } finally {
      setWaiting(false);
    }
  }

  if (!enabled) return null;

  return (
    <div className="chat-widget">
      {open ? (
        <section
          aria-labelledby="chat-title"
          className="chat-panel"
          id="chat-panel"
          onKeyDown={(event) => {
            if (event.key === "Escape") close();
          }}
        >
          <header className="chat-header">
            <h2 id="chat-title">Ask Natyarasa</h2>
            <button aria-label="Close chat" className="icon-button" onClick={close} type="button">
              <X size={18} />
            </button>
          </header>
          <p className="chat-note">
            Answers are written by AI from the school&apos;s public information and can be wrong,
            so please check anything important with us. Please don&apos;t share personal details
            here. <Link href="/privacy#chat-assistant">How the chat works</Link>
          </p>
          <div aria-live="polite" className="chat-log" ref={log}>
            {turns.length === 0 ? (
              <p className="chat-turn assistant">
                Hello! Ask me about classes, terms or how to join.
              </p>
            ) : null}
            {turns.map((turn, index) => (
              <p className={`chat-turn ${turn.role}`} key={index}>
                {turn.content}
              </p>
            ))}
            {waiting ? <p className="chat-turn assistant">Typing…</p> : null}
            {error ? (
              <div className="alert error" role="alert">
                {error}
              </div>
            ) : null}
          </div>
          <form className="chat-form" onSubmit={send}>
            <label className="sr-only" htmlFor="chat-question">
              Your question
            </label>
            <input
              autoComplete="off"
              id="chat-question"
              maxLength={1000}
              onChange={(event) => setDraft(event.target.value)}
              placeholder="Type your question"
              ref={input}
              value={draft}
            />
            <button
              aria-label="Send"
              className="primary-action"
              disabled={waiting || !draft.trim()}
              type="submit"
            >
              <Send size={16} />
            </button>
          </form>
        </section>
      ) : null}
      <button
        aria-controls="chat-panel"
        aria-expanded={open}
        className="primary-action chat-launcher"
        onClick={() => (open ? close() : setOpen(true))}
        ref={opener}
        type="button"
      >
        <MessageCircle size={18} />
        Ask a question
      </button>
    </div>
  );
}
