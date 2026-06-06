"use client";

import Link from "next/link";
import { useAuth } from "@/contexts/auth-context";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";

const sections = [
  { title: "Mood Tracker", description: "Log daily mood and track trends", href: "/mood" },
  { title: "Stress Assessment", description: "Evaluate stress levels and get tips", href: "/stress" },
  { title: "Healthy Habits", description: "Track sleep, water, exercise, and screen time", href: "/habits" },
  { title: "Gamification", description: "Earn XP, badges, and daily streaks", href: "/gamification" },
  { title: "AI Assistant", description: "Get personalized wellness advice", href: "/assistant" },
  { title: "HBSC Analytics", description: "Compare your habits with peer data", href: "/hbsc" },
  { title: "Positivity Wall", description: "Share and receive encouragement", href: "/social" },
  { title: "Profile", description: "Manage your account and preferences", href: "/profile" },
];

export default function DashboardPage() {
  const { user } = useAuth();

  return (
    <>
      <section className="mb-8">
        <h1 className="text-2xl font-semibold">Welcome back, {user?.name}! 👋</h1>
        <p className="mt-2 text-muted-foreground">Here&apos;s your MyWell dashboard</p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {sections.map((section) => (
          <Link key={section.title} href={section.href}>
            <Card className="cursor-pointer transition-all hover:shadow-lg hover:scale-105 h-full">
              <CardTitle>{section.title}</CardTitle>
              <CardDescription className="mt-2">{section.description}</CardDescription>
            </Card>
          </Link>
        ))}
      </section>
    </>
  );
}

