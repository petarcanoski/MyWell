"use client";

import { useEffect, useMemo, useState } from "react";
import { useAuth } from "@/contexts/auth-context";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { createHabitCheckIn, getHabitHistory, getHabitStats } from "@/api/habits";
import type { HabitCheckInInput, HabitHistory, HabitStats } from "@/types/habit";

const initialForm: HabitCheckInInput = {
  sleep_hours: 8,
  water_glasses: 6,
  activity_minutes: 30,
  screen_time_minutes: 120,
};

export default function HabitsPage() {
  const { token, user } = useAuth();
  const [form, setForm] = useState<HabitCheckInInput>(initialForm);
  const [history, setHistory] = useState<HabitHistory | null>(null);
  const [stats, setStats] = useState<HabitStats | null>(null);
  const [loading, setLoading] = useState(false);
  const [pageLoading, setPageLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const wellnessScore = useMemo(() => {
    const sleep = Math.min(100, (form.sleep_hours / 9) * 100);
    const water = Math.min(100, (form.water_glasses / 8) * 100);
    const activity = Math.min(100, (form.activity_minutes / 60) * 100);
    const screenBalance = Math.max(0, 100 - (form.screen_time_minutes / 240) * 100);
    return Math.round((sleep + water + activity + screenBalance) / 4);
  }, [form]);

  const loadData = async () => {
    if (!token) return;
    try {
      setPageLoading(true);
      setError(null);
      const [historyData, statsData] = await Promise.all([
        getHabitHistory(token, 30),
        getHabitStats(token),
      ]);
      setHistory(historyData);
      setStats(statsData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load habits data");
    } finally {
      setPageLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const onSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!token || loading) return;

    try {
      setLoading(true);
      setError(null);
      setSuccess(null);
      await createHabitCheckIn(token, form);
      await loadData();
      setSuccess("Habit check-in saved!");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save habit check-in");
    } finally {
      setLoading(false);
    }
  };

  if (!token || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-500">Please log in to track your habits.</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="mx-auto max-w-5xl space-y-6">
        <section>
          <h1 className="bg-gradient-to-r from-emerald-600 to-teal-600 bg-clip-text text-3xl font-bold text-transparent">
            Healthy Habits Tracker
          </h1>
          <p className="mt-2 text-muted-foreground">
            Track sleep, hydration, activity, and screen time to build daily streaks.
          </p>
        </section>

        {error && <Card className="border-red-300 bg-red-50 text-red-700">{error}</Card>}
        {success && <Card className="border-green-300 bg-green-50 text-green-700">{success}</Card>}

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <CardTitle className="mb-2">Daily Check-In</CardTitle>
            <CardDescription className="mb-4">Log today&apos;s core wellbeing habits.</CardDescription>

            <form className="space-y-4" onSubmit={onSubmit}>
              <label className="block text-sm font-medium">
                Sleep Hours
                <input
                  type="number"
                  min={0}
                  max={24}
                  step={0.5}
                  value={form.sleep_hours}
                  onChange={(event) => setForm((prev) => ({ ...prev, sleep_hours: Number(event.target.value) }))}
                  className="mt-1 w-full rounded-md border px-3 py-2 text-black"
                />
              </label>

              <label className="block text-sm font-medium">
                Water Glasses
                <input
                  type="number"
                  min={0}
                  max={30}
                  value={form.water_glasses}
                  onChange={(event) => setForm((prev) => ({ ...prev, water_glasses: Number(event.target.value) }))}
                  className="mt-1 w-full rounded-md border px-3 py-2 text-black"
                />
              </label>

              <label className="block text-sm font-medium">
                Physical Activity (minutes)
                <input
                  type="number"
                  min={0}
                  max={600}
                  value={form.activity_minutes}
                  onChange={(event) => setForm((prev) => ({ ...prev, activity_minutes: Number(event.target.value) }))}
                  className="mt-1 w-full rounded-md border px-3 py-2 text-black"
                />
              </label>

              <label className="block text-sm font-medium">
                Screen Time (minutes)
                <input
                  type="number"
                  min={0}
                  max={1440}
                  value={form.screen_time_minutes}
                  onChange={(event) => setForm((prev) => ({ ...prev, screen_time_minutes: Number(event.target.value) }))}
                  className="mt-1 w-full rounded-md border px-3 py-2 text-black"
                />
              </label>

              <div className="rounded-md border bg-muted/40 p-3 text-sm">
                Estimated wellness score: <strong>{wellnessScore}/100</strong>
              </div>

              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? "Saving..." : "Save Daily Habits"}
              </Button>
            </form>
          </Card>

          <div className="space-y-4">
            <Card>
              <CardTitle>Streak</CardTitle>
              {pageLoading ? (
                <CardDescription className="mt-2">Loading...</CardDescription>
              ) : (
                <div className="mt-3 space-y-1 text-sm">
                  <p>Current: <strong>{stats?.current_streak_days ?? 0} days</strong></p>
                  <p>Longest: <strong>{stats?.longest_streak_days ?? 0} days</strong></p>
                  <p>Total check-ins: <strong>{stats?.total_entries ?? 0}</strong></p>
                </div>
              )}
            </Card>

            <Card>
              <CardTitle>30-Day Averages</CardTitle>
              {pageLoading ? (
                <CardDescription className="mt-2">Loading...</CardDescription>
              ) : history ? (
                <div className="mt-3 space-y-1 text-sm">
                  <p>Sleep: <strong>{history.average_sleep_hours} hrs</strong></p>
                  <p>Water: <strong>{history.average_water_glasses} glasses</strong></p>
                  <p>Activity: <strong>{history.average_activity_minutes} min</strong></p>
                  <p>Screen: <strong>{history.average_screen_time_minutes} min</strong></p>
                </div>
              ) : (
                <CardDescription className="mt-2">No data yet.</CardDescription>
              )}
            </Card>
          </div>
        </div>

        <Card>
          <CardTitle>Recent Habit Entries</CardTitle>
          <CardDescription className="mt-1">Latest check-ins from the last 30 days.</CardDescription>
          <div className="mt-3 space-y-2">
            {history?.entries.length ? (
              history.entries.slice(0, 10).map((entry) => (
                <div key={entry.id} className="grid grid-cols-2 gap-2 rounded-md border p-3 text-sm sm:grid-cols-5">
                  <p className="font-medium">{entry.date}</p>
                  <p>Sleep {entry.sleep_hours}h</p>
                  <p>Water {entry.water_glasses}</p>
                  <p>Activity {entry.activity_minutes}m</p>
                  <p>Screen {entry.screen_time_minutes}m</p>
                </div>
              ))
            ) : (
              <p className="text-sm text-muted-foreground">No habit entries yet.</p>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}

