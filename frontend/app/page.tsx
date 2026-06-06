"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardDescription, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/contexts/auth-context";

export default function HomePage() {
  const { isAuthenticated } = useAuth();

  return (
    <AppShell>
      <section className="mb-8 text-center">
        <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Welcome to MyWell</h1>
        <p className="mt-3 text-muted-foreground">
          {isAuthenticated
            ? "Your personal mental wellbeing companion"
            : "A modern mental wellbeing app for adolescents, based on HBSC evidence."}
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" aria-label="Feature cards">
        {isAuthenticated ? (
          <>
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0 }}
            >
              <Link href="/dashboard">
                <Card className="h-full transition-transform hover:-translate-y-1">
                  <CardTitle>Dashboard</CardTitle>
                  <CardDescription className="mt-2">
                    View your mood, stress, habits, and overall progress.
                  </CardDescription>
                </Card>
              </Link>
            </motion.div>
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.05 }}
            >
              <Link href="/dashboard">
                <Card className="h-full transition-transform hover:-translate-y-1">
                  <CardTitle>HBSC Insights</CardTitle>
                  <CardDescription className="mt-2">
                    Compare your habits with youth trends and recommendations.
                  </CardDescription>
                </Card>
              </Link>
            </motion.div>
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >

              <Link href="/assistant">
                <Card className="h-full transition-transform hover:-translate-y-1">
                  <CardTitle>AI Assistant</CardTitle>
                  <CardDescription className="mt-2">
                    Talk through stress, mood, and habits with your personal wellness assistant.
                  </CardDescription>
                </Card>
              </Link>
            </motion.div>
          </>
        ) : (
          <>
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0 }}
            >
              <Link href="/login">
                <Card className="h-full transition-transform hover:-translate-y-1">
                  <CardTitle>Login</CardTitle>
                  <CardDescription className="mt-2">Sign in to your existing account</CardDescription>
                </Card>
              </Link>
            </motion.div>
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.05 }}
            >
              <Link href="/register">
                <Card className="h-full transition-transform hover:-translate-y-1">
                  <CardTitle>Sign Up</CardTitle>
                  <CardDescription className="mt-2">Create a new MyWell account today</CardDescription>
                </Card>
              </Link>
            </motion.div>
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <Card className="h-full transition-transform hover:-translate-y-1">
                <CardTitle>About</CardTitle>
                <CardDescription className="mt-2">
                  Built for adolescents aged 11-15, based on HBSC research.
                </CardDescription>
              </Card>
            </motion.div>
          </>
        )}
      </section>
    </AppShell>
  );
}

