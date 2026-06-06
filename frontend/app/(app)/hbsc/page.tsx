"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/contexts/auth-context";
import { Card, CardDescription, CardTitle, CardContent } from "@/components/ui/card";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

interface DashboardData {
  user_id: string;
  age: number | null;
  gender: string | null;
  period_days: number;
  categories: Array<{
    name: string;
    data: Array<{
      date: string;
      value: number;
      label?: string;
    }>;
    average: number | null;
    min: number | null;
    max: number | null;
  }>;
  summary: Record<string, number>;
}

export default function HBSCPage() {
  const { token } = useAuth();
  const [data, setData] = useState<DashboardData | null>(null);
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      if (!token) return;

      try {
        setLoading(true);
        const response = await fetch(
          `${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/hbsc/dashboard?days=${days}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        if (response.ok) {
          const result: DashboardData = await response.json();
          setData(result);
        }
      } catch (error) {
        console.error("Failed to fetch dashboard:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();
  }, [token, days]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="text-center">
          <div className="text-2xl mb-2">📊 Loading your dashboard...</div>
          <p className="text-muted-foreground">Aggregating your wellness data</p>
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center py-12">
        <div className="text-2xl mb-2">📊 No data yet</div>
        <p className="text-muted-foreground">Start tracking your mood, stress, and habits to see visualizations!</p>
      </div>
    );
  }

  const categoryColors: Record<string, string> = {
    mood: "#f59e0b",
    stress: "#ef4444",
    sleep: "#3b82f6",
    screen_time: "#8b5cf6",
    activity: "#10b981",
  };

  return (
    <div className="space-y-8">
      <section>
        <h1 className="text-3xl font-bold mb-2">📊 Your Wellness Dashboard</h1>
        <p className="text-muted-foreground mb-6">
          Interactive visualizations of your mood, stress, sleep, and activity patterns
        </p>

        {/* Period selector */}
        <div className="flex gap-2 mb-6">
          {[7, 14, 30, 60, 90].map((d) => (
            <button
              key={d}
              onClick={() => setDays(d)}
              className={`px-4 py-2 rounded-lg font-medium transition-all ${
                days === d
                  ? "bg-gradient-to-r from-purple-500 to-pink-500 text-white"
                  : "bg-muted hover:bg-muted-foreground/20"
              }`}
            >
              {d}d
            </button>
          ))}
        </div>
      </section>

      {/* Summary stats */}
      {Object.keys(data.summary).length > 0 && (
        <section>
          <h2 className="text-xl font-semibold mb-4">📈 Summary Stats</h2>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            {Object.entries(data.summary).map(([key, value]) => (
              <Card key={key} className="bg-gradient-to-br from-blue-50 to-indigo-50">
                <CardContent className="pt-6">
                  <div className="text-3xl font-bold text-main mb-1">
                    {typeof value === "number" ? value.toFixed(1) : value}
                  </div>
                  <div className="text-sm text-muted-foreground capitalize">
                    {key.replace("_avg", "").replace("_", " ")} avg
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </section>
      )}

      {/* Charts grid */}
      <section className="grid gap-6 lg:grid-cols-2">
        {data.categories.map((category) => (
          <Card key={category.name} className="col-span-full lg:col-span-1">
            <CardContent className="pt-6">
              <h3 className="text-lg font-semibold mb-4 capitalize flex items-center gap-2">
                <span className="text-2xl">
                  {category.name === "mood" && "😊"}
                  {category.name === "stress" && "😰"}
                  {category.name === "sleep" && "😴"}
                  {category.name === "screen_time" && "📱"}
                  {category.name === "activity" && "🏃"}
                </span>
                {category.name.replace("_", " ")}
              </h3>

              {/* Stats line */}
              {category.average !== null && (
                <div className="grid grid-cols-3 gap-4 mb-6 text-sm">
                  <div className="bg-blue-50 p-3 rounded-lg">
                    <div className="text-xl font-bold text-blue-600">
                      {category.average.toFixed(1)}
                    </div>
                    <div className="text-xs text-muted-foreground">Average</div>
                  </div>
                  {category.min !== null && (
                    <div className="bg-green-50 p-3 rounded-lg">
                      <div className="text-xl font-bold text-green-600">
                        {category.min.toFixed(1)}
                      </div>
                      <div className="text-xs text-muted-foreground">Min</div>
                    </div>
                  )}
                  {category.max !== null && (
                    <div className="bg-red-50 p-3 rounded-lg">
                      <div className="text-xl font-bold text-red-600">
                        {category.max.toFixed(1)}
                      </div>
                      <div className="text-xs text-muted-foreground">Max</div>
                    </div>
                  )}
                </div>
              )}

              {/* Chart */}
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={category.data}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="date"
                    tick={{ fontSize: 12 }}
                    tickFormatter={(date) => {
                      const d = new Date(date);
                      return `${d.getMonth() + 1}/${d.getDate()}`;
                    }}
                  />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip
                    formatter={(value) => {
                      if (typeof value === 'number') {
                        return value.toFixed(1);
                      }
                      return value;
                    }}
                    labelFormatter={(label) => {
                      const d = new Date(label);
                      return d.toLocaleDateString();
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="value"
                    stroke={categoryColors[category.name] || "#8884d8"}
                    strokeWidth={2}
                    dot={{ r: 4 }}
                    activeDot={{ r: 6 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        ))}
      </section>

      {/* Info section */}
      <Card className="bg-gradient-to-r from-purple-50 to-pink-50">
        <CardContent className="pt-6">
          <h3 className="font-semibold mb-2">💡 Wellness Insights</h3>
          <p className="text-sm text-muted-foreground">
            This dashboard aggregates your recent activity from the Mood Tracker, Stress Assessment, and Healthy
            Habits. Track patterns over time to understand what impacts your wellbeing most!
          </p>
        </CardContent>
      </Card>
    </div>
  );
}


