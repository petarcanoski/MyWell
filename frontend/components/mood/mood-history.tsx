"use client";

import { Card } from "@/components/ui/card";
import type { MoodResponse } from "@/types/mood";

const MOOD_LABELS: Record<number, string> = {
  1: "😢 Terrible",
  2: "😞 Bad",
  3: "😔 Poor",
  4: "😕 Meh",
  5: "😐 Okay",
  6: "🙂 Good",
  7: "😊 Great",
  8: "😄 Awesome",
  9: "😃 Excellent",
  10: "🤩 Amazing",
};

function getMoodColor(mood: number): string {
  if (mood <= 3) return "bg-red-100 border-red-300 text-red-800";
  if (mood <= 5) return "bg-yellow-100 border-yellow-300 text-yellow-800";
  return "bg-green-100 border-green-300 text-green-800";
}

interface MoodHistoryProps {
  entries: MoodResponse[];
  loading?: boolean;
}

export function MoodHistory({ entries, loading }: MoodHistoryProps) {
  if (loading) {
    return (
      <Card className="p-6">
        <p className="text-center text-gray-500">Loading mood history...</p>
      </Card>
    );
  }

  if (entries.length === 0) {
    return (
      <Card className="p-6">
        <p className="text-center text-gray-500">
          No mood entries yet. Start tracking your mood! 📝
        </p>
      </Card>
    );
  }

  return (
    <div className="space-y-3">
      <h3 className="text-lg font-semibold">Recent Mood History</h3>
      {entries.map((entry) => {
        const date = new Date(entry.created_at);
        const formatted = date.toLocaleDateString("en-US", {
          month: "short",
          day: "numeric",
          hour: "2-digit",
          minute: "2-digit",
        });

        return (
          <Card
            key={entry.id}
            className={`p-4 border-l-4 ${getMoodColor(entry.mood)}`}
          >
            <div className="flex justify-between items-start gap-4">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-2xl">{MOOD_LABELS[entry.mood]}</span>
                  <span className="text-sm text-gray-600">{formatted}</span>
                </div>
                {entry.notes && (
                  <p className="text-sm text-gray-700">{entry.notes}</p>
                )}
              </div>
              <div className="text-right">
                <span className="text-3xl font-bold">{entry.mood}</span>
                <span className="text-xs text-gray-500 block">/10</span>
              </div>
            </div>
          </Card>
        );
      })}
    </div>
  );
}

