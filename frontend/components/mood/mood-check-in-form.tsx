"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { createMoodCheckIn } from "@/api/mood";
import { useAuth } from "@/contexts/auth-context";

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

interface MoodCheckInFormProps {
  onSuccess?: () => void;
}

export function MoodCheckInForm({ onSuccess }: MoodCheckInFormProps) {
  const { token } = useAuth();
  const [mood, setMood] = useState(7);
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) return;

    setLoading(true);
    setError(null);
    setSuccess(false);

    try {
      await createMoodCheckIn(token, {
        mood,
        notes: notes.trim() || undefined,
      });
      setSuccess(true);
      setMood(7);
      setNotes("");
      onSuccess?.();

      // Auto-hide success message after 3 seconds
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save mood");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="p-6 w-full max-w-md mx-auto">
      <h2 className="text-2xl font-bold mb-6">How are you feeling today?</h2>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Mood Slider */}
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <label className="text-lg font-semibold">Mood</label>
            <span className="text-3xl">{MOOD_LABELS[mood]}</span>
          </div>

          <div className="flex items-center gap-4">
            <input
              type="range"
              min="1"
              max="10"
              value={mood}
              onChange={(e) => setMood(Number(e.target.value))}
              disabled={loading}
              className="w-full h-2 bg-gradient-to-r from-red-400 to-green-400 rounded-lg appearance-none cursor-pointer"
              style={{
                background: `linear-gradient(to right, #f87171 0%, #fbbf24 50%, #86efac 100%)`,
              }}
            />
            <span className="text-lg font-bold w-8 text-center">{mood}</span>
          </div>

          <div className="flex justify-between text-xs text-gray-500">
            <span>Worst (1)</span>
            <span>Best (10)</span>
          </div>
        </div>

        {/* Notes Textarea */}
        <div className="space-y-2">
          <label htmlFor="notes" className="block text-sm font-medium">
            Notes (optional)
          </label>
          <textarea
            id="notes"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            disabled={loading}
            placeholder="What's on your mind? (max 500 characters)"
            maxLength={500}
            className="w-full px-3 py-2 border text-black border-gray-300 rounded-md text-sm placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
            rows={4}
          />
          <p className="text-xs text-white">
            {notes.length}/500 characters
          </p>
        </div>

        {/* Messages */}
        {error && (
          <div className="p-3 bg-red-100 border border-red-400 text-red-700 rounded-md text-sm">
            {error}
          </div>
        )}

        {success && (
          <div className="p-3 bg-green-100 border border-green-400 text-green-700 rounded-md text-sm">
            ✅ Mood saved successfully!
          </div>
        )}

        {/* Submit Button */}
        <Button
          type="submit"
          disabled={loading}
          className="w-full bg-gradient-to-r from-blue-500 to-purple-500 hover:from-blue-600 hover:to-purple-600 text-white font-semibold py-2 rounded-lg transition-all"
        >
          {loading ? "Saving..." : "Save Mood Check-In"}
        </Button>
      </form>
    </Card>
  );
}

