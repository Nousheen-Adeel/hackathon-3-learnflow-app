"use client";

import { useState } from "react";
import AgentPanel from "@/components/AgentPanel";

const TABS = [
  { id: "concepts", label: "Learn Concepts", icon: "📚" },
  { id: "code-review", label: "Code Review", icon: "🔍" },
  { id: "debug", label: "Debug Help", icon: "🐛" },
  { id: "exercise", label: "Exercises", icon: "💪" },
  { id: "progress", label: "Progress", icon: "📊" },
] as const;

export default function Home() {
  const [activeTab, setActiveTab] = useState<string>("concepts");

  return (
    <div className="flex h-screen bg-gray-950 text-white">
      {/* Sidebar */}
      <aside className="w-64 bg-gray-900 border-r border-gray-800 flex flex-col">
        {/* Logo */}
        <div className="p-6 border-b border-gray-800">
          <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
            LearnFlow
          </h1>
          <p className="text-xs text-gray-500 mt-1">AI-Powered Learning Platform</p>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-1">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? "bg-blue-600/20 text-blue-400 border border-blue-600/30"
                  : "text-gray-400 hover:bg-gray-800 hover:text-gray-200"
              }`}
            >
              <span className="text-lg">{tab.icon}</span>
              {tab.label}
            </button>
          ))}
        </nav>

        {/* Footer */}
        <div className="p-4 border-t border-gray-800">
          <div className="text-xs text-gray-600">
            <p>Built with Skills Library</p>
            <p className="mt-1">Hackathon III Project</p>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col">
        {/* Header */}
        <header className="h-14 border-b border-gray-800 flex items-center px-6">
          <h2 className="font-semibold text-gray-200">
            {TABS.find((t) => t.id === activeTab)?.icon}{" "}
            {TABS.find((t) => t.id === activeTab)?.label}
          </h2>
          <div className="ml-auto flex items-center gap-2">
            <span className="inline-block w-2 h-2 rounded-full bg-green-500" />
            <span className="text-xs text-gray-500">Agents Online</span>
          </div>
        </header>

        {/* Agent Panel */}
        <div className="flex-1 overflow-hidden">
          <AgentPanel activeAgent={activeTab} />
        </div>
      </main>
    </div>
  );
}
