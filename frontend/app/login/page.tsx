"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, CalendarCheck2, Clock, Eye, EyeOff, Lock, Users } from "lucide-react";
import { loginUser } from "@/lib/api";
import { LiveClock, BentoInputLabel, BENTO_INPUT_CLASS } from "@/components/bento/primitives";
import { SparkBars } from "@/components/bento/charts";

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsSubmitting(true);

    try {
      await loginUser({ username, password });
      router.push("/homepage");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen w-full bg-[#f3f2ef] p-4 sm:p-6 lg:p-10 flex items-center justify-center">
      <div className="w-full max-w-[1120px] grid grid-cols-1 gap-4 lg:grid-cols-12 animate-bento-in">
        {/* Left Bento Brand Panel */}
        <div className="lg:col-span-7 flex flex-col justify-between gap-4">
          <div className="rounded-[28px] bg-[#1b1a18] p-7 sm:p-10 text-white flex flex-col justify-between gap-8 min-h-[340px]">
            <div className="flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <span className="flex h-11 w-11 items-center justify-center rounded-[15px] bg-white/10">
                  <span className="grid grid-cols-2 gap-[3px]">
                    <span className="h-2 w-2 rounded-[3px] bg-[#ff7a29]" />
                    <span className="h-2 w-2 rounded-[3px] bg-white" />
                    <span className="h-2 w-2 rounded-[3px] bg-white/80" />
                    <span className="h-2 w-2 rounded-[3px] bg-[#ffe7b3]" />
                  </span>
                </span>
                <div>
                  <div className="font-display text-xl font-bold tracking-tight">
                    WorkGrid
                  </div>
                  <div className="text-xs text-[#c9c6bf]">
                    People, Attendance & Leave OS
                  </div>
                </div>
              </div>
              <span className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3.5 py-1.5 text-xs font-medium text-[#c9c6bf]">
                <span className="h-2 w-2 rounded-full bg-[#ff7a29]" />
                <LiveClock />
              </span>
            </div>

            <div className="space-y-4">
              <h1 className="font-display text-3xl sm:text-5xl font-bold leading-[1.06] tracking-tight">
                Attendance, leave &amp; teams in one calm Bento workspace.
              </h1>
              <p className="max-w-lg text-sm sm:text-base text-[#c9c6bf] leading-relaxed">
                Track daily punch logs, review leave requests on a drag-and-drop
                approval board, explore team calendars, and onboard new employees
                faster.
              </p>
            </div>

            <div className="flex flex-wrap gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3.5 py-1.5 text-xs font-medium text-white">
                <Clock className="h-3.5 w-3.5 text-[#ff7a29]" /> Live Punch Clock
              </span>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3.5 py-1.5 text-xs font-medium text-white">
                <CalendarCheck2 className="h-3.5 w-3.5 text-[#ffe7b3]" /> Shared Calendar
              </span>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3.5 py-1.5 text-xs font-medium text-white">
                <Users className="h-3.5 w-3.5 text-[#d8f0dc]" /> Employee Directory
              </span>
            </div>
          </div>

          {/* Bottom mini Bento KPI preview strip */}
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3">
            <div className="rounded-[24px] bg-[#d8f0dc] p-5 text-[#1b1a18]">
              <div className="text-xs font-medium text-[#1f6a33]">On-time rate</div>
              <div className="mt-1 font-display text-3xl font-bold tabular-nums">
                94%
              </div>
              <div className="mt-3">
                <SparkBars
                  data={[72, 81, 86, 84, 92, 94]}
                  color="#1f6a33"
                  highlightColor="#1b1a18"
                  height={28}
                />
              </div>
            </div>
            <div className="rounded-[24px] bg-[#ffe7b3] p-5 text-[#1b1a18]">
              <div className="text-xs font-medium text-[#8a5a00]">Open requests</div>
              <div className="mt-1 font-display text-3xl font-bold tabular-nums">
                5
              </div>
              <div className="mt-2 text-xs text-[#5c5952]">
                3 pending · 2 in review
              </div>
            </div>
            <div className="col-span-2 sm:col-span-1 rounded-[24px] bg-[#ffd9d6] p-5 text-[#1b1a18]">
              <div className="text-xs font-medium text-[#8f2d27]">December holidays</div>
              <div className="mt-1 font-display text-3xl font-bold tabular-nums">
                2
              </div>
              <div className="mt-2 text-xs text-[#5c5952]">
                Dec 25 · Dec 31
              </div>
            </div>
          </div>
        </div>

        {/* Right Sign-in Form Card */}
        <div className="lg:col-span-5 flex flex-col gap-4">
          <div className="flex-1 rounded-[28px] border border-[#e7e4dc] bg-white p-7 sm:p-9 flex flex-col justify-center">
            <div className="mb-7">
              <div className="inline-flex items-center gap-1.5 rounded-full bg-[#f7f6f3] border border-[#e7e4dc] px-3 py-1 text-xs font-medium text-[#5c5952]">
                <Lock className="h-3 w-3 text-[#9a3c00]" /> Workspace Sign In
              </div>
              <h2 className="mt-4 font-display text-3xl font-bold tracking-tight text-[#1b1a18]">
                Welcome back
              </h2>
              <p className="mt-1.5 text-sm text-[#5c5952]">
                Sign in with your FastAPI backend credentials to continue.
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <BentoInputLabel htmlFor="username" required>
                  Username
                </BentoInputLabel>
                <input
                  id="username"
                  type="text"
                  autoComplete="username"
                  required
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  placeholder="Enter your username"
                  className={BENTO_INPUT_CLASS}
                />
              </div>

              <div>
                <BentoInputLabel htmlFor="password" required>
                  Password
                </BentoInputLabel>
                <div className="relative">
                  <input
                    id="password"
                    type={showPassword ? "text" : "password"}
                    autoComplete="current-password"
                    required
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    placeholder="Enter your password"
                    className={`${BENTO_INPUT_CLASS} pr-11`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((v) => !v)}
                    aria-label={showPassword ? "Hide password" : "Show password"}
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 flex h-7 w-7 items-center justify-center rounded-full text-[#5c5952] hover:bg-[#f3f2ef] hover:text-[#1b1a18]"
                  >
                    {showPassword ? (
                      <EyeOff className="h-4 w-4" />
                    ) : (
                      <Eye className="h-4 w-4" />
                    )}
                  </button>
                </div>
              </div>

              {error && (
                <div
                  role="alert"
                  className="rounded-[14px] border border-[#f4c0bc] bg-[#ffd9d6] px-4 py-2.5 text-xs font-medium text-[#8f2d27]"
                >
                  {error}
                </div>
              )}

              <button
                type="submit"
                disabled={isSubmitting}
                className="bento-pill mt-2 flex min-h-[50px] w-full items-center justify-center gap-2 bg-[#ff7a29] px-6 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17] disabled:opacity-60"
              >
                {isSubmitting ? "Signing in..." : "Sign in"}
                <ArrowRight className="h-4 w-4" />
              </button>
            </form>

            <div className="my-6 flex items-center gap-3">
              <div className="h-px flex-1 bg-[#e7e4dc]" />
              <span className="text-[11px] font-medium uppercase tracking-wider text-[#9a968e]">
                or explore demo UI
              </span>
              <div className="h-px flex-1 bg-[#e7e4dc]" />
            </div>

            <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
              <Link
                href="/admin"
                className="bento-pill flex min-h-[44px] items-center justify-center gap-1.5 bg-[#1b1a18] px-4 text-xs font-semibold text-white hover:bg-[#2f2d29]"
              >
                Admin Dashboard
                <ArrowRight className="h-3.5 w-3.5 text-[#ff7a29]" />
              </Link>
              <Link
                href="/homepage"
                className="bento-pill flex min-h-[44px] items-center justify-center gap-1.5 border border-[#d6d3cc] bg-[#f7f6f3] px-4 text-xs font-semibold text-[#1b1a18] hover:bg-[#eae7e0]"
              >
                My Dashboard
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            </div>
          </div>

          <div className="rounded-[20px] border border-[#e7e4dc] bg-white px-5 py-3.5 flex items-center justify-between text-xs text-[#5c5952]">
            <span>FastAPI backend proxy</span>
            <code className="rounded-full bg-[#f7f6f3] px-2.5 py-0.5 font-mono text-[11px] text-[#1b1a18]">
              POST /api/login
            </code>
          </div>
        </div>
      </div>
    </div>
  );
}
