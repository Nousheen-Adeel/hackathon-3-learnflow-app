"use client";

interface ChatMessageProps {
  message: string;
  role: "user" | "agent";
  agent?: string;
}

export default function ChatMessage({ message, role, agent }: ChatMessageProps) {
  const isUser = role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-[80%] rounded-lg px-4 py-3 ${
          isUser
            ? "bg-blue-600 text-white"
            : "bg-gray-800 text-gray-100 border border-gray-700"
        }`}
      >
        {!isUser && agent && (
          <span className="inline-block text-xs font-semibold bg-purple-600 text-white px-2 py-0.5 rounded mb-2">
            {agent}
          </span>
        )}
        <div className="whitespace-pre-wrap text-sm leading-relaxed">
          {message.split("```").map((part, i) =>
            i % 2 === 1 ? (
              <pre
                key={i}
                className="bg-gray-900 rounded p-3 my-2 overflow-x-auto text-xs font-mono border border-gray-700"
              >
                <code>{part}</code>
              </pre>
            ) : (
              <span key={i}>{part}</span>
            )
          )}
        </div>
      </div>
    </div>
  );
}
