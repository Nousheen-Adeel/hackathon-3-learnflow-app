import { NextRequest, NextResponse } from "next/server";

const AGENT_URLS: Record<string, string> = {
  concepts: process.env.CONCEPTS_AGENT_URL || "http://concepts-agent:8000",
  "code-review": process.env.CODE_REVIEW_AGENT_URL || "http://code-review-agent:8000",
  debug: process.env.DEBUG_AGENT_URL || "http://debug-agent:8000",
  exercise: process.env.EXERCISE_AGENT_URL || "http://exercise-agent:8000",
  progress: process.env.PROGRESS_AGENT_URL || "http://progress-agent:8000",
  triage: process.env.TRIAGE_AGENT_URL || "http://triage-agent:8000",
};

export async function POST(request: NextRequest) {
  const body = await request.json();
  const agent = body.agent || "triage";
  const url = AGENT_URLS[agent] || AGENT_URLS.triage;

  try {
    const response = await fetch(`${url}/process`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_id: body.session_id || "default",
        input: body.input,
        context: body.context || {},
      }),
    });
    const data = await response.json();
    return NextResponse.json(data);
  } catch {
    return NextResponse.json(
      { output: "Service temporarily unavailable. Please try again.", agent: agent },
      { status: 200 }
    );
  }
}
