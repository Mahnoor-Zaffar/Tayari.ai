import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { EvaluationDashboard } from "@/features/evaluation/components/EvaluationDashboard";
import { useEvaluation } from "@/features/evaluation/hooks/use-evaluation";

vi.mock("@/features/evaluation/hooks/use-evaluation", () => ({ useEvaluation: vi.fn() }));

const evaluation = {
  evaluation_id: "e1",
  interview_id: "i1",
  overall_score: 3.8,
  overall_score_100: 76,
  hire_verdict: "lean-hire",
  dimensions: [
    { key: "relevance", label: "Relevance", score: 4, evidence: "Stayed on topic" },
    { key: "impact", label: "Impact", score: 3.5, evidence: "Gave one number" },
    { key: "specificity", label: "Specificity", score: 3.9, evidence: "Named the system" },
  ],
  question_scores: [],
  strengths: ["Clear structure"],
  improvements: ["More numbers"],
  recommendations: ["Practice STAR"],
  status: "completed",
};

function mockEvaluation(overrides = {}) {
  vi.mocked(useEvaluation).mockReturnValue({
    evaluation: { ...evaluation, ...overrides },
    interview: { company: "Acme", role: "Engineer", type: "behavioral" },
    isLoading: false,
    isPolling: false,
    isError: false,
    isNotFound: false,
  } as unknown as ReturnType<typeof useEvaluation>);
}

describe("EvaluationDashboard", () => {
  beforeEach(() => vi.clearAllMocks());

  it("renders a stored evaluation", () => {
    mockEvaluation();
    render(<EvaluationDashboard interviewId="i1" />);
    expect(screen.getByText("Interview Evaluation")).toBeInTheDocument();
    expect(screen.getAllByText("Relevance").length).toBeGreaterThan(0);
    expect(screen.getByText("Lean Hire")).toBeInTheDocument();
  });

  it("shows no score when the evaluation failed", () => {
    mockEvaluation({ status: "failed", overall_score: 0, dimensions: [] });
    render(<EvaluationDashboard interviewId="i1" />);
    expect(screen.getByText(/couldn.t score this interview/)).toBeInTheDocument();
    expect(screen.queryByText("Overall Score")).not.toBeInTheDocument();
  });
});
