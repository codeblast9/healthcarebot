"use client";
import { useState, useRef, useEffect } from "react";
import { Send, Loader2, ChevronDown, ChevronUp } from "lucide-react";
import { askQuestion, AskResponse, SourceChunk } from "@/lib/api";

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: SourceChunk[];
  confidence?: string;
}

export default function ChatPanel() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [expandedSources, setExpandedSources] = useState<number | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = async () => {
    const q = input.trim();
    if (!q || loading) return;

    setMessages((prev) => [...prev, { role: "user", content: q }]);
    setInput("");
    setLoading(true);

    try {
      const res: AskResponse = await askQuestion(q, sessionId);
      if (!sessionId) setSessionId(res.session_id);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.answer,
          sources: res.sources,
          confidence: res.confidence,
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error fetching response. Try again." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const confidenceColor = (c?: string) => {
    if (c === "high") return "text-green-600";
    if (c === "medium") return "text-yellow-600";
    return "text-red-500";
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 p-4">
        {messages.length === 0 && (
          <p className="text-center text-gray-400 text-sm mt-10">
            Upload a PDF and start asking questions.
          </p>
        )}
        {messages.map((msg, idx) => (
          <div key={idx} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm
              ${msg.role === "user"
                ? "bg-blue-600 text-white"
                : "bg-gray-100 text-gray-800"}`}>
              <p>{msg.content}</p>

              {/* Confidence badge */}
              {msg.role === "assistant" && msg.confidence && (
                <p className={`text-xs mt-1 font-medium ${confidenceColor(msg.confidence)}`}>
                  Confidence: {msg.confidence}
                </p>
              )}

              {/* Sources toggle */}
              {msg.role === "assistant" && msg.sources && msg.sources.length > 0 && (
                <div className="mt-2">
                  <button
                    onClick={() => setExpandedSources(expandedSources === idx ? null : idx)}
                    className="flex items-center gap-1 text-xs text-blue-500 hover:underline"
                  >
                    {expandedSources === idx ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                    {msg.sources.length} source{msg.sources.length > 1 ? "s" : ""}
                  </button>
                  {expandedSources === idx && (
                    <div className="mt-2 space-y-2">
                      {msg.sources.map((src, si) => (
                        <div key={si} className="bg-white border border-gray-200 rounded-lg p-2 text-xs">
                          <p className="font-semibold text-gray-600">
                            {src.document} — page {src.page}
                          </p>
                          <p className="text-gray-500 mt-1 line-clamp-3">{src.chunk}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 rounded-2xl px-4 py-3">
              <Loader2 className="w-4 h-4 animate-spin text-gray-400" />
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="border-t p-4 flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder="Ask a question about the uploaded document..."
          className="flex-1 border border-gray-300 rounded-xl px-4 py-2
                     text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          onClick={send}
          disabled={loading || !input.trim()}
          className="bg-blue-600 text-white rounded-xl px-4 py-2
                     hover:bg-blue-700 disabled:opacity-50 transition"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}