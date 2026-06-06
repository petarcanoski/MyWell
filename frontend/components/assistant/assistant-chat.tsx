"use client";

import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { Send, Sparkles } from "lucide-react";
import { useAuth } from "@/contexts/auth-context";
import { fetchAssistantHistory, sendAssistantMessage } from "@/api/assistant";
import type { AssistantMessage } from "@/types/assistant";
import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";

function formatTime(value: string) {
  try {
    return new Intl.DateTimeFormat(undefined, {
      hour: "2-digit",
      minute: "2-digit",
    }).format(new Date(value));
  } catch {
    return value;
  }
}

export function AssistantChat() {
  const { token, user } = useAuth();
  const [messages, setMessages] = useState<AssistantMessage[]>([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement | null>(null);

  const greeting = useMemo(
    () => `Hi ${user?.name ?? "there"} — I can help you reflect, reset, or plan a small next step.`,
    [user?.name],
  );

  useEffect(() => {
    const loadHistory = async () => {
      if (!token) {
        setHistoryLoading(false);
        return;
      }

      try {
        setHistoryLoading(true);
        const data = await fetchAssistantHistory(token, 50);
        setMessages(data.messages);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load history.");
      } finally {
        setHistoryLoading(false);
      }
    };

    loadHistory();
  }, [token]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!token || !message.trim() || loading) return;

    const outgoing = message.trim();
    setMessage("");
    setLoading(true);
    setError(null);

    const optimisticUserMessage: AssistantMessage = {
      id: `local-${Date.now()}`,
      user_id: user?.id ?? "me",
      role: "user",
      message: outgoing,
      created_at: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, optimisticUserMessage]);

    try {
      const reply = await sendAssistantMessage(token, { message: outgoing });
      setMessages((prev) => [...prev, { ...reply, user_id: user?.id ?? "me" } as AssistantMessage]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send message.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
      <Card className="flex min-h-[70vh] flex-col">
        <div className="border-b border-border p-6">
          <CardTitle className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-primary" aria-hidden="true" />
            AI Wellness Assistant
          </CardTitle>
          <CardDescription className="mt-2">{greeting}</CardDescription>
          {error ? <p className="mt-3 text-sm text-red-500">{error}</p> : null}
        </div>

        <div className="flex-1 space-y-4 overflow-y-auto p-6">
          {historyLoading ? (
            <p className="text-sm text-muted-foreground">Loading your conversation...</p>
          ) : messages.length === 0 ? (
            <div className="rounded-lg border border-dashed border-border p-6 text-sm text-muted-foreground">
              Start with how you are feeling, what is stressing you, or what kind of support you want today.
            </div>
          ) : (
            messages.map((item) => (
              <article
                key={item.id}
                className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-6 ${
                  item.role === "assistant"
                    ? "mr-auto bg-primary/10 text-foreground"
                    : "ml-auto bg-muted text-foreground"
                }`}
              >
                <div className="mb-1 flex items-center justify-between gap-3 text-[11px] uppercase tracking-wide text-muted-foreground">
                  <span>{item.role === "assistant" ? "MyWell" : "You"}</span>
                  <span>{formatTime(item.created_at)}</span>
                </div>
                <p className="whitespace-pre-wrap">{item.message}</p>
                {item.role === "assistant" && item.evidence && item.evidence.length > 0 ? (
                  <details className="mt-3 rounded-lg border border-border/70 bg-background/70 px-3 py-2 text-xs text-muted-foreground">
                    <summary className="cursor-pointer list-none font-medium text-foreground">
                      Why I said this
                    </summary>
                    <ul className="mt-2 space-y-1">
                      {item.evidence.map((evidence) => (
                        <li key={evidence.text}>
                          {evidence.link ? (
                            <Link
                              href={evidence.link}
                              className="text-primary hover:underline"
                            >
                              • {evidence.text}
                            </Link>
                          ) : (
                            <>• {evidence.text}</>
                          )}
                        </li>
                      ))}
                    </ul>
                  </details>
                ) : null}
              </article>
            ))
          )}
          <div ref={bottomRef} />
        </div>

        <form onSubmit={handleSubmit} className="border-t border-border p-4">
          <label className="sr-only" htmlFor="assistant-message">
            Message the AI wellness assistant
          </label>
          <textarea
            id="assistant-message"
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Try: I have exams this week and feel overwhelmed."
            className="min-h-28 w-full resize-none rounded-lg border border-border bg-background px-4 py-3 text-sm outline-none transition focus:border-primary"
          />
          <div className="mt-3 flex items-center justify-between gap-3">
            <p className="text-xs text-muted-foreground">
              The assistant uses your wellness data to give supportive, practical suggestions.
            </p>
            <Button type="submit" className="gap-2" disabled={loading || !message.trim()}>
              <Send className="h-4 w-4" />
              {loading ? "Sending..." : "Send"}
            </Button>
          </div>
        </form>
      </Card>

      <Card className="h-fit">
        <CardTitle>How it helps</CardTitle>
        <CardDescription className="mt-2">
          Your messages are saved in the local SQLite database, and the assistant can use your recent mood,
          stress, and habit history to tailor responses.
        </CardDescription>
        <ul className="mt-4 space-y-3 text-sm text-muted-foreground">
          <li>• Reflect on mood patterns and stressful moments</li>
          <li>• Get practical coping ideas and quick resets</li>
          <li>• Keep an ongoing conversation you can revisit later</li>
        </ul>
      </Card>
    </div>
  );
}

