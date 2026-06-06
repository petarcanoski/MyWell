"use client";

import { Card } from "@/components/ui/card";
import type { MoodStats } from "@/types/mood";

function getMoodColor(mood: number | null): string {
  if (!mood) return "bg-gray-100";
  if (mood <= 3) return "bg-red-100 text-red-600";
  if (mood <= 5) return "bg-yellow-100 text-yellow-600";
  if (mood <= 7) return "bg-blue-100 text-blue-600";
  return "bg-green-100 text-green-600";
}

function getMoodEmoji(mood: number | null): string {
  if (!mood) return "❓";
  if (mood <= 3) return "😞";
  if (mood <= 5) return "😐";
  if (mood <= 7) return "😊";
  return "😄";
}

interface MoodStatsProps {
  stats: MoodStats;
  loading?: boolean;
}

export function MoodStats({ stats, loading }: MoodStatsProps) {
  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[1, 2, 3].map((i) => (
          <Card key={i} className="p-6 animate-pulse">
            <div className="h-20 bg-gray-200 rounded" />
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {/* Total Entries */}
      <Card className="p-6 bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200">
        <div className="text-center">
          <p className="text-sm text-gray-600 mb-2">Total Check-ins</p>
          <p className="text-4xl font-bold text-blue-600">
            {stats.total_entries}
          </p>
          <p className="text-xs text-gray-500 mt-2">Since tracking started</p>
        </div>
      </Card>

      {/* Average Mood (30 days) */}
      <Card className={`p-6 bg-gradient-to-br border-2 ${getMoodColor(stats.average_mood)}`}>
        <div className="text-center">
          <p className="text-sm text-gray-600 mb-2">30-Day Average</p>
          <div className="text-5xl mb-2">{getMoodEmoji(stats.average_mood)}</div>
          <p className="text-3xl font-bold">{stats.average_mood.toFixed(1)}</p>
          <p className="text-xs text-gray-500 mt-2">/10</p>
        </div>
      </Card>

      {/* Last 7 Days Average */}
      <Card className={`p-6 bg-gradient-to-br border-2 ${getMoodColor(stats.last_7_day_average)}`}>
        <div className="text-center">
          <p className="text-sm text-gray-600 mb-2">Last 7 Days</p>
          <div className="text-5xl mb-2">
            {getMoodEmoji(stats.last_7_day_average)}
          </div>
          {stats.last_7_day_average ? (
            <>
              <p className="text-3xl font-bold">
                {stats.last_7_day_average.toFixed(1)}
              </p>
              <p className="text-xs text-gray-500 mt-2">/10</p>
            </>
          ) : (
            <p className="text-gray-500 mt-2">No data yet</p>
          )}
        </div>
      </Card>
    </div>
  );
}

/**
 * Simple trend indicator component
 */
interface MoodTrendProps {
  previous: number | null;
  current: number | null;
}

export function MoodTrend({ previous, current }: MoodTrendProps) {
  if (!previous || !current) return null;

  const diff = current - previous;
  const isImproving = diff > 0;

  if (diff === 0) {
    return (
      <div className="flex items-center gap-2 text-sm">
        <span className="text-gray-500">→</span>
        <span className="text-gray-600">Stable</span>
      </div>
    );
  }

  return (
    <div className={`flex items-center gap-2 text-sm ${isImproving ? "text-green-600" : "text-red-600"}`}>
      <span>{isImproving ? "↗" : "↘"}</span>
      <span>
        {isImproving ? "Better" : "Lower"} by {Math.abs(diff).toFixed(1)} points
      </span>
    </div>
  );
}


