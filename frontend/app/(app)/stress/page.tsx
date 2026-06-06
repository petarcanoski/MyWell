"use client";

import { useEffect, useMemo, useState } from "react";
import { useAuth } from "@/contexts/auth-context";
import { assessStress, getLatestStressAssessment, getStressHistory } from "@/api/stress";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import type { StressAssessmentResult, StressHistory } from "@/types/stress";

const QUESTIONS = [
  "I felt under pressure from schoolwork.",
  "I had trouble relaxing after school.",
  "I felt worried about social situations.",
  "I slept poorly because of stress.",
  "I felt overwhelmed by daily responsibilities.",
];

const ANSWER_OPTIONS = [
  { value: 1, label: "Never" },
  { value: 2, label: "Rarely" },
  { value: 3, label: "Sometimes" },
  { value: 4, label: "Often" },
  { value: 5, label: "Always" },
];

function stressLevelTone(level: StressAssessmentResult["level"] | null): string {
  if (level === "low") return "text-green-600";
  if (level === "moderate") return "text-amber-600";
  if (level === "high") return "text-red-600";
  return "text-gray-600";
}

export default function StressAssessmentPage() {
  const { token, user } = useAuth();
  const [answers, setAnswers] = useState<number[]>(Array(QUESTIONS.length).fill(0));
  const [latest, setLatest] = useState<StressAssessmentResult | null>(null);
  const [history, setHistory] = useState<StressHistory | null>(null);
  const [result, setResult] = useState<StressAssessmentResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [pageLoading, setPageLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const canSubmit = useMemo(() => answers.every((answer) => answer >= 1 && answer <= 5), [answers]);

  const loadData = async () => {
    if (!token) return;
    try {
      setPageLoading(true);
      const [latestData, historyData] = await Promise.all([
        getLatestStressAssessment(token),
        getStressHistory(token, 10),
      ]);
      setLatest(latestData);
      setHistory(historyData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load stress data");
    } finally {
      setPageLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const onAnswerChange = (index: number, value: number) => {
    setAnswers((prev) => {
      const next = [...prev];
      next[index] = value;
      return next;
    });
  };

  const onSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!token || !canSubmit || loading) return;

    try {
      setLoading(true);
      setError(null);
      const assessment = await assessStress(token, { answers });
      setResult(assessment);
      setLatest(assessment);
      setAnswers(Array(QUESTIONS.length).fill(0));
      const refreshedHistory = await getStressHistory(token, 10);
      setHistory(refreshedHistory);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit assessment");
    } finally {
      setLoading(false);
    }
  };

  if (!token || !user) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <p className="text-gray-500">Please log in to complete a stress assessment.</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="mx-auto max-w-5xl space-y-6">
        <section>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-indigo-600 to-cyan-600 bg-clip-text text-transparent">
            Stress Assessment
          </h1>
          <p className="mt-2 text-muted-foreground">
            Answer 5 quick questions to measure your stress and get personalized suggestions.
          </p>
        </section>

        {error && <Card className="border-red-300 bg-red-50 text-red-700">{error}</Card>}

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <CardTitle className="mb-2">Questionnaire</CardTitle>
            <CardDescription className="mb-4">Choose one answer per question.</CardDescription>

            <form className="space-y-5" onSubmit={onSubmit}>
              {QUESTIONS.map((question, index) => (
                <div key={question} className="rounded-lg border p-3">
                  <p className="mb-3 text-sm font-medium">{index + 1}. {question}</p>
                  <div className="grid grid-cols-2 gap-2 sm:grid-cols-5">
                    {ANSWER_OPTIONS.map((option) => (
                      <button
                        type="button"
                        key={`${question}-${option.value}`}
                        className={`rounded-md border px-2 py-2 text-xs transition ${
                          answers[index] === option.value
                            ? "border-primary bg-primary/10 text-primary"
                            : "hover:bg-muted"
                        }`}
                        onClick={() => onAnswerChange(index, option.value)}
                      >
                        {option.label}
                      </button>
                    ))}
                  </div>
                </div>
              ))}

              <Button type="submit" disabled={!canSubmit || loading} className="w-full">
                {loading ? "Calculating..." : "Submit Stress Assessment"}
              </Button>
            </form>
          </Card>

          <div className="space-y-4">
            <Card>
              <CardTitle>Latest Result</CardTitle>
              {pageLoading ? (
                <CardDescription className="mt-2">Loading latest result...</CardDescription>
              ) : latest ? (
                <div className="mt-3 space-y-2">
                  <p className="text-sm">
                    Score: <strong>{latest.score}/{latest.max_score}</strong> ({latest.percentage}%)
                  </p>
                  <p className={`text-sm font-semibold capitalize ${stressLevelTone(latest.level)}`}>
                    {latest.level} stress
                  </p>
                  <p className="text-sm text-muted-foreground">{latest.recommendation}</p>
                </div>
              ) : (
                <CardDescription className="mt-2">No assessments yet.</CardDescription>
              )}
            </Card>

            <Card>
              <CardTitle>Summary</CardTitle>
              {pageLoading ? (
                <CardDescription className="mt-2">Loading summary...</CardDescription>
              ) : history ? (
                <div className="mt-3 space-y-2 text-sm">
                  <p>Total assessments: <strong>{history.total_assessments}</strong></p>
                  <p>Average score: <strong>{history.average_score}</strong></p>
                  <p className={`capitalize ${stressLevelTone(history.latest_level)}`}>
                    Latest level: <strong>{history.latest_level ?? "n/a"}</strong>
                  </p>
                </div>
              ) : (
                <CardDescription className="mt-2">No summary available.</CardDescription>
              )}
            </Card>
          </div>
        </div>

        {result && (
          <Card className="border-indigo-200 bg-indigo-50">
            <CardTitle>Your Personalized Recommendation</CardTitle>
            <CardDescription className="mt-2 text-indigo-900">{result.recommendation}</CardDescription>
            <ul className="mt-3 list-inside list-disc space-y-1 text-sm text-indigo-950">
              {result.actions.map((action) => (
                <li key={action}>{action}</li>
              ))}
            </ul>
          </Card>
        )}

        <Card>
          <CardTitle>Assessment History</CardTitle>
          <CardDescription className="mt-1">Most recent 10 submissions</CardDescription>
          <div className="mt-3 space-y-2">
            {history?.entries.length ? (
              history.entries.map((entry) => (
                <div key={entry.id} className="flex items-center justify-between rounded-md border p-3 text-sm">
                  <div>
                    <p className="font-medium">{new Date(entry.created_at).toLocaleString()}</p>
                    <p className={`capitalize ${stressLevelTone(entry.level)}`}>{entry.level} stress</p>
                  </div>
                  <p className="font-semibold">{entry.score}/{entry.max_score}</p>
                </div>
              ))
            ) : (
              <p className="text-sm text-muted-foreground">No previous assessments.</p>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}

