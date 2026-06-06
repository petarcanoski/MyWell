"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/contexts/auth-context";
import { MoodCheckInForm } from "@/components/mood/mood-check-in-form";
import { MoodHistory } from "@/components/mood/mood-history";
import { MoodStats } from "@/components/mood/mood-stats";
import {
  getMoodHistory,
  getMoodStats,
  getTodayMood,
} from "@/api/mood";
import type { MoodResponse, MoodStats as MoodStatsType } from "@/types/mood";

export default function MoodTrackerPage() {
  const { token, user } = useAuth();
  const [todayMood, setTodayMood] = useState<MoodResponse | null>(null);
  const [moodHistory, setMoodHistory] = useState<MoodResponse[]>([]);
  const [stats, setStats] = useState<MoodStatsType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    if (!token) return;

    try {
      setLoading(true);
      setError(null);

      const [todayData, historyData, statsData] = await Promise.all([
        getTodayMood(token).catch(() => null),
        getMoodHistory(token, 30),
        getMoodStats(token),
      ]);

      setTodayMood(todayData);
      setMoodHistory(historyData.entries);
      setStats(statsData);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load mood data"
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  if (!token || !user) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <p className="text-gray-500">Please log in to track your mood...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen px-4 py-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-2">
            Mood Tracker
          </h1>
          <p className="text-gray-600">
            Track your daily mood and discover patterns in your mental wellbeing
          </p>
        </div>

        {/* Error Message */}
        {error && (
          <div className="p-4 mb-6 bg-red-100 border border-red-400 text-red-700 rounded-lg">
            {error}
          </div>
        )}

        {/* Main Content - Grid Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Check-in Form */}
          <div className="lg:col-span-1">
            <MoodCheckInForm onSuccess={loadData} />
          </div>

          {/* Right Column - Stats & History */}
          <div className="lg:col-span-2 space-y-6">
            {/* Stats Cards */}
            {stats && <MoodStats stats={stats} loading={loading} />}

            {/* Today's Mood Badge */}
            {todayMood && (
              <div className="bg-gradient-to-r from-purple-100 to-pink-100 border-2 border-purple-300 rounded-lg p-4">
                <p className="text-sm text-gray-600 mb-2">Today&apos;s Mood</p>
                <div className="flex items-center justify-between">
                  <p className="text-2xl font-semibold">
                    {todayMood.mood}/10
                  </p>
                  <p className="text-4xl">
                    {todayMood.mood <= 3
                      ? "😞"
                      : todayMood.mood <= 5
                        ? "😐"
                        : todayMood.mood <= 7
                          ? "😊"
                          : "😄"}
                  </p>
                </div>
                {todayMood.notes && (
                  <p className="text-sm text-gray-700 mt-3">
                    <strong>Note:</strong> {todayMood.notes}
                  </p>
                )}
              </div>
            )}

            {/* Mood History */}
            <div>
              <h2 className="text-xl font-bold mb-4">Mood History</h2>
              <MoodHistory
                entries={moodHistory.slice(0, 10)}
                loading={loading}
              />
            </div>
          </div>
        </div>

        {/* Bottom Section - All History (Optional Expandable) */}
        {moodHistory.length > 10 && (
          <div className="mt-8">
            <details className="cursor-pointer">
              <summary className="text-lg font-semibold text-blue-600 hover:text-blue-700">
                View All {moodHistory.length} Entries
              </summary>
              <div className="mt-4">
                <MoodHistory entries={moodHistory} />
              </div>
            </details>
          </div>
        )}
      </div>
    </div>
  );
}



