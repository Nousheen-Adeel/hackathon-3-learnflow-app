"use client";

import { useState, useRef, useEffect } from "react";
import ChatMessage from "./ChatMessage";
import CodeEditor from "./CodeEditor";

interface Message {
  id: string;
  content: string;
  role: "user" | "agent";
  agent?: string;
}

interface AgentPanelProps {
  activeAgent: string;
}

export default function AgentPanel({ activeAgent }: AgentPanelProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [code, setCode] = useState("# Enter your code here\n");
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => crypto.randomUUID());
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const showCodeEditor = activeAgent === "code-review" || activeAgent === "debug";

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    const trimmed = input.trim();
    if (!trimmed && !showCodeEditor) return;

    const userContent = showCodeEditor
      ? `${trimmed}\n\n\`\`\`\n${code}\n\`\`\``
      : trimmed;

    const userMsg: Message = {
      id: crypto.randomUUID(),
      content: userContent,
      role: "user",
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const resp = await fetch("/api/agent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          input: userContent,
          agent: activeAgent,
          session_id: sessionId,
          context: showCodeEditor ? { code } : {},
        }),
      });
      const data = await resp.json();

      const agentMsg: Message = {
        id: crypto.randomUUID(),
        content: data.output || "No response received.",
        role: "agent",
        agent: data.agent || activeAgent,
      };
      setMessages((prev) => [...prev, agentMsg]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          content: "Failed to connect to agent service.",
          role: "agent",
          agent: "system",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Code Editor (conditional) */}
      {showCodeEditor && (
        <div className="border-b border-gray-700 p-4">
          <p className="text-xs text-gray-400 mb-2 font-medium uppercase tracking-wide">
            Code Editor
          </p>
          <CodeEditor
            value={code}
            onChange={(v) => setCode(v || "")}
            height="200px"
          />
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-20">
            <p className="text-lg">Ask me anything about programming</p>
            <p className="text-sm mt-2">
              {activeAgent === "concepts" && "I'll explain concepts with examples"}
              {activeAgent === "code-review" && "Paste your code above and ask for a review"}
              {activeAgent === "debug" && "Share your error and code to get debugging help"}
              {activeAgent === "exercise" && "I'll generate coding exercises for you"}
              {activeAgent === "progress" && "Track your learning journey"}
            </p>
          </div>
        )}
        {messages.map((msg) => (
          <ChatMessage
            key={msg.id}
            message={msg.content}
            role={msg.role}
            agent={msg.agent}
          />
        ))}
        {loading && (
          <div className="flex justify-start mb-4">
            <div className="bg-gray-800 rounded-lg px-4 py-3 border border-gray-700">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" />
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce [animation-delay:0.1s]" />
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce [animation-delay:0.2s]" />
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="border-t border-gray-700 p-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
            placeholder={
              showCodeEditor
                ? "Describe what you need help with..."
                : "Type your question..."
            }
            className="flex-1 bg-gray-800 text-white rounded-lg px-4 py-2.5 border border-gray-700 focus:outline-none focus:border-blue-500 placeholder-gray-500"
            disabled={loading}
          />
          <button
            onClick={sendMessage}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 text-white px-6 py-2.5 rounded-lg font-medium transition-colors"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
