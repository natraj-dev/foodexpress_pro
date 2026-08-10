import { useEffect, useRef, useState } from "react";
import { chatApi } from "../api/endpoints";
import { useAuth } from "../context/AuthContext";
import Button from "./ui/Button";
import Spinner from "./ui/Spinner";

export default function ChatPanel({ threadType, orderId, receiverId, placeholder = "Type a message...", emptyText = "No messages yet. Say hello!" }) {
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const bottomRef = useRef(null);

  async function load(silent = false) {
    if (!silent) setLoading(true);
    try {
      const params = { thread_type: threadType };
      if (orderId) params.order_id = orderId;
      if (receiverId) params.counterpart_id = receiverId;
      const { data } = await chatApi.list(params);
      setMessages(data);
    } finally {
      if (!silent) setLoading(false);
    }
  }

  useEffect(() => {
    load();
    const interval = setInterval(() => load(true), 5000);
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [threadType, orderId, receiverId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send() {
    if (!text.trim()) return;
    setSending(true);
    try {
      await chatApi.send({ thread_type: threadType, order_id: orderId, receiver_id: receiverId, content: text.trim() });
      setText("");
      await load(true);
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="flex flex-col h-[420px] border border-paper-dim rounded-xl2 overflow-hidden bg-white">
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {loading ? (
          <Spinner />
        ) : messages.length === 0 ? (
          <p className="text-sm text-slate-faint text-center mt-8">{emptyText}</p>
        ) : (
          messages.map((m) => {
            const mine = m.sender_id === user.id && !m.is_ai_generated;
            return (
              <div key={m.id} className={`flex ${mine ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[75%] rounded-xl2 px-3.5 py-2 text-sm ${
                    m.is_ai_generated ? "bg-saffron-light text-ink" : mine ? "bg-ember text-white" : "bg-paper text-ink"
                  }`}
                >
                  {m.is_ai_generated && <p className="text-[10px] font-bold uppercase text-saffron mb-0.5">AI Assistant</p>}
                  {m.content}
                </div>
              </div>
            );
          })
        )}
        <div ref={bottomRef} />
      </div>
      <div className="border-t border-paper-dim p-3 flex gap-2">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder={placeholder}
          className="flex-1 rounded-full border border-paper-dim px-4 py-2 text-sm outline-none focus:border-ember"
        />
        <Button size="sm" onClick={send} loading={sending}>Send</Button>
      </div>
    </div>
  );
}
