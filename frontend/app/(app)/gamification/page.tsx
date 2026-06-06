"use client";

import { useEffect, useMemo, useState } from "react";
import { useAuth } from "@/contexts/auth-context";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { awardXp, getTodayChallenge, getUserProgress } from "@/api/gamification";
import type { AwardXpResponse, DailyChallenge, GamificationAction, UserProgress } from "@/types/gamification";

const ACTIONS: { action: GamificationAction; label: string }[] = [
  { action: "daily_login", label: "Claim Daily Login XP" },
  { action: "mood_checkin", label: "Mood Check-in XP" },
  { action: "stress_assessment", label: "Stress Assessment XP" },
  { action: "habit_checkin", label: "Habit Check-in XP" },
  { action: "challenge_complete", label: "Complete Daily Challenge" },
];

export default function GamificationPage() {
  const { token, user } = useAuth();
  const [progress, setProgress] = useState<UserProgress | null>(null);
  const [challenge, setChallenge] = useState<DailyChallenge | null>(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState<GamificationAction | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [lastAward, setLastAward] = useState<AwardXpResponse | null>(null);

  const unlockedBadges = useMemo(
    () => progress?.badges.filter((badge) => badge.unlocked) ?? [],
    [progress],
  );

  const loadData = async () => {
    if (!token) return;
    try {
      setLoading(true);
      setError(null);
      const [progressData, challengeData] = await Promise.all([
        getUserProgress(token),
        getTodayChallenge(token),
      ]);
      setProgress(progressData);
      setChallenge(challengeData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load gamification data");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const handleAward = async (action: GamificationAction) => {
    if (!token) return;
    try {
      setActionLoading(action);
      setError(null);
      const result = await awardXp(token, action);
      setLastAward(result);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to award XP");
    } finally {
      setActionLoading(null);
    }
  };

  if (!token || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-500">Please log in to view your gamification progress.</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="mx-auto max-w-5xl space-y-6">
        <section>
          <h1 className="bg-gradient-to-r from-amber-500 to-orange-600 bg-clip-text text-3xl font-bold text-transparent">
            Gamification Hub
          </h1>
          <p className="mt-2 text-muted-foreground">
            Earn XP, unlock badges, and maintain your wellbeing streak.
          </p>
        </section>

        {error && <Card className="border-red-300 bg-red-50 text-red-700">{error}</Card>}

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <CardTitle>XP Progress</CardTitle>
            {loading ? (
              <CardDescription className="mt-2">Loading progress...</CardDescription>
            ) : progress ? (
              <div className="mt-4 space-y-4">
                <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
                  <div className="rounded-md border p-3 text-center">
                    <p className="text-xs text-muted-foreground">XP</p>
                    <p className="text-xl font-bold">{progress.xp}</p>
                  </div>
                  <div className="rounded-md border p-3 text-center">
                    <p className="text-xs text-muted-foreground">Level</p>
                    <p className="text-xl font-bold">{progress.level}</p>
                  </div>
                  <div className="rounded-md border p-3 text-center">
                    <p className="text-xs text-muted-foreground">Streak</p>
                    <p className="text-xl font-bold">{progress.streak_days}d</p>
                  </div>
                  <div className="rounded-md border p-3 text-center">
                    <p className="text-xs text-muted-foreground">To Next</p>
                    <p className="text-xl font-bold">{progress.xp_to_next_level}</p>
                  </div>
                </div>

                <div>
                  <div className="mb-1 flex items-center justify-between text-xs">
                    <span>Level progress</span>
                    <span>{progress.progress_percent}%</span>
                  </div>
                  <div className="h-3 w-full rounded-full bg-muted">
                    <div
                      className="h-3 rounded-full bg-gradient-to-r from-amber-400 to-orange-500"
                      style={{ width: `${progress.progress_percent}%` }}
                    />
                  </div>
                </div>
              </div>
            ) : null}
          </Card>

          <Card>
            <CardTitle>Daily Challenge</CardTitle>
            {loading ? (
              <CardDescription className="mt-2">Loading challenge...</CardDescription>
            ) : challenge ? (
              <div className="mt-3 space-y-2 text-sm">
                <p className="font-medium">{challenge.title}</p>
                <p className="text-muted-foreground">{challenge.description}</p>
                <p>Reward: <strong>{challenge.xp_reward} XP</strong></p>
                <p>Status: <strong>{challenge.completed ? "Completed" : "Pending"}</strong></p>
              </div>
            ) : null}
          </Card>
        </div>

        <Card>
          <CardTitle>Actions</CardTitle>
          <CardDescription className="mt-1">Trigger events to earn XP and rewards.</CardDescription>
          <div className="mt-4 grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {ACTIONS.map((item) => (
              <Button
                key={item.action}
                variant="ghost"
                className="justify-start border"
                disabled={actionLoading !== null}
                onClick={() => handleAward(item.action)}
              >
                {actionLoading === item.action ? "Processing..." : item.label}
              </Button>
            ))}
          </div>

          {lastAward && (
            <div className="mt-4 rounded-md border bg-green-50 p-3 text-sm text-green-700">
              <p><strong>{lastAward.message}</strong></p>
              <p>Awarded: {lastAward.awarded_xp} XP | Total XP: {lastAward.total_xp}</p>
              {lastAward.newly_unlocked_badges.length > 0 && (
                <p>
                  New badges: {lastAward.newly_unlocked_badges.map((badge) => `${badge.icon} ${badge.title}`).join(", ")}
                </p>
              )}
            </div>
          )}
        </Card>

        <Card>
          <CardTitle>Badges</CardTitle>
          <CardDescription className="mt-1">{unlockedBadges.length} unlocked</CardDescription>
          <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {(progress?.badges ?? []).map((badge) => (
              <div
                key={badge.id}
                className={`rounded-md border p-3 text-sm ${badge.unlocked ? "bg-amber-50" : "bg-muted/40 opacity-70"}`}
              >
                <p className="text-xl">{badge.icon}</p>
                <p className="mt-1 font-medium">{badge.title}</p>
                <p className="text-xs text-muted-foreground">{badge.description}</p>
                <p className="mt-2 text-xs">{badge.unlocked ? "Unlocked" : "Locked"}</p>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}

