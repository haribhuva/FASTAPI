"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowUpRight,
  Check,
  Download,
  TrendingUp,
  UserPlus,
  X,
} from "lucide-react";
import { AppShell } from "@/components/bento/app-shell";
import {
  AvatarBadge,
  LiveClock,
  StatusPill,
} from "@/components/bento/primitives";
import {
  AttendanceOverviewChart,
  RingGauge,
  SparkArea,
  SparkBars,
  type OverviewPoint,
} from "@/components/bento/charts";
import { useWorkspace } from "@/lib/workspace-context";
import { TODAY_ISO } from "@/lib/seed-data";
import { exportToCsv, formatShortDate } from "@/lib/utils";
import type { Department } from "@/lib/types";

const RANGE_OPTIONS = [
  { id: "7d", label: "7D" },
  { id: "14d", label: "14D" },
  { id: "month", label: "Dec" },
] as const;

export default function AdminDashboardPage() {
  const { state, moveRequestStage, notify } = useWorkspace();
  const [range, setRange] = useState<"7d" | "14d" | "month">("7d");

  const metrics = useMemo(() => {
    const total = state.employees.length;
    const todayRecords = state.attendance.filter((r) => r.date === TODAY_ISO);
    const punchedInCount = state.employees.filter((e) => e.punchState === "in").length;
    const presentCount = Math.max(
      punchedInCount,
      todayRecords.filter((r) => r.status === "present" || r.status === "wfh").length
    );
    const onLeave = state.employees.filter((e) => e.status === "On Leave").length;
    const absentToday = todayRecords.filter((r) => r.status === "absent").length;
    const totalLate = state.employees.reduce((sum, e) => sum + e.lateCount, 0);
    const totalEarly = state.employees.reduce((sum, e) => sum + e.earlyCount, 0);
    const avgRate = total
      ? Math.round(
          state.employees.reduce((sum, e) => sum + e.attendanceRate, 0) / total
        )
      : 0;
    const pendingCount = state.requests.filter(
      (r) => r.stage === "pending" || r.stage === "review"
    ).length;

    return {
      total,
      presentCount,
      onLeave,
      absentToday: absentToday + onLeave,
      totalLate,
      totalEarly,
      avgRate,
      pendingCount,
    };
  }, [state.employees, state.attendance, state.requests]);

  const chartData: OverviewPoint[] = useMemo(() => {
    const days = [1, 2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22];
    const selectedDays =
      range === "7d" ? days.slice(-7) : range === "14d" ? days.slice(-14) : days;

    return selectedDays.map((day) => {
      const key = `2026-12-${String(day).padStart(2, "0")}`;
      const dayRecords = state.attendance.filter((r) => r.date === key);
      const present = dayRecords.filter(
        (r) => r.status === "present" || r.status === "half-day"
      ).length;
      const remote = dayRecords.filter((r) => r.status === "wfh").length;
      const late = dayRecords.filter(
        (r) => r.status === "late" || r.status === "half-late"
      ).length;
      const absent = dayRecords.filter(
        (r) => r.status === "absent" || r.status === "leave"
      ).length;
      return {
        label: `${day}`,
        present: present || 6,
        remote,
        late,
        absent,
      };
    });
  }, [range, state.attendance]);

  const departments = useMemo(() => {
    const map = new Map<Department, { count: number; present: number; avgRate: number }>();
    state.employees.forEach((emp) => {
      const prev = map.get(emp.department) ?? { count: 0, present: 0, avgRate: 0 };
      map.set(emp.department, {
        count: prev.count + 1,
        present: prev.present + (emp.punchState === "in" ? 1 : 0),
        avgRate: prev.avgRate + emp.attendanceRate,
      });
    });
    return Array.from(map.entries())
      .map(([name, val]) => ({
        name,
        count: val.count,
        present: val.present,
        avgRate: Math.round(val.avgRate / val.count),
      }))
      .sort((a, b) => b.count - a.count);
  }, [state.employees]);

  const pendingApprovals = useMemo(
    () =>
      state.requests
        .filter((r) => r.stage === "pending" || r.stage === "review")
        .slice(0, 5),
    [state.requests]
  );

  const recentCheckIns = useMemo(() => {
    return [...state.employees]
      .sort((a, b) => {
        const score = (s: string) => (s === "in" ? 2 : s === "out" ? 1 : 0);
        return score(b.punchState) - score(a.punchState);
      })
      .slice(0, 6);
  }, [state.employees]);

  function handleExport() {
    exportToCsv(
      "workgrid-admin-summary.csv",
      state.employees.map((e) => ({
        Code: e.code,
        Name: e.name,
        Department: e.department,
        Role: e.role,
        Status: e.status,
        PunchState: e.punchState,
        AttendanceRate: `${e.attendanceRate}%`,
        LateCount: e.lateCount,
      }))
    );
    notify("Exported team attendance CSV");
  }

  return (
    <AppShell
      headerLeft={
        <div>
          <div className="text-sm font-medium text-[#5c5952]">
            Tuesday, 22 December 2026 · Admin Control
          </div>
          <h1 className="mt-1 font-display text-3xl sm:text-[34px] font-bold leading-tight tracking-tight text-[#1b1a18]">
            Workforce overview
          </h1>
        </div>
      }
      headerActions={
        <>
          <button
            type="button"
            onClick={handleExport}
            className="bento-pill inline-flex min-h-[44px] items-center gap-2 border border-[#d6d3cc] bg-white px-[18px] text-sm font-medium text-[#1b1a18] hover:bg-[#f7f6f3]"
          >
            <Download className="h-4 w-4" />
            Export CSV
          </button>
          <Link
            href="/employees/new"
            className="bento-pill inline-flex min-h-[44px] items-center gap-2 bg-[#ff7a29] px-5 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
          >
            <UserPlus className="h-4 w-4" />
            Add employee
          </Link>
        </>
      }
    >
      {/* Hero Banner Card (inspired by Lumen v42 Pipeline Hero, themed in Bento ink) */}
      <section className="rounded-[24px] bg-[#1b1a18] p-6 sm:p-7 text-white animate-bento-in">
        <div className="flex flex-wrap items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-[#c9c6bf]">
              <span className="h-2 w-2 rounded-full bg-[#5bd17a]" />
              Live shift pulse · <LiveClock />
            </div>
            <div className="flex flex-wrap items-baseline gap-3">
              <span className="font-display text-4xl sm:text-[52px] font-bold leading-none tabular-nums">
                {metrics.avgRate}%
              </span>
              <span className="inline-flex items-center gap-1 rounded-full bg-[#d8f0dc]/20 px-2.5 py-0.5 text-xs font-semibold text-[#a5e7b5]">
                <TrendingUp className="h-3.5 w-3.5" /> +3.4% vs Nov
              </span>
            </div>
            <p className="max-w-lg text-sm text-[#c9c6bf]">
              {metrics.presentCount} of {metrics.total} employees are checked in
              today. {metrics.pendingCount} requests are waiting in the approval
              pipeline.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-5">
            <div className="hidden sm:block">
              <RingGauge
                value={metrics.avgRate}
                size={96}
                strokeWidth={9}
                color="#ff7a29"
                label="Rate"
              />
            </div>
            <div className="flex flex-col gap-2">
              <Link
                href="/requests"
                className="bento-pill inline-flex min-h-[48px] items-center justify-center gap-2 bg-[#ff7a29] px-6 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
              >
                Review {metrics.pendingCount} requests
                <ArrowUpRight className="h-4 w-4" />
              </Link>
              <Link
                href="/calendar"
                className="bento-pill inline-flex min-h-[42px] items-center justify-center gap-1.5 bg-white/10 px-5 text-xs font-medium text-white hover:bg-white/18"
              >
                Open team calendar
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Four KPI Cards with Embedded Mini-Graphs (Lumen v42 pattern) */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <div className="flex flex-col justify-between rounded-[24px] bg-[#dce8f7] p-6 text-[#1b1a18]">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Total employees</span>
              <span className="rounded-full bg-white/65 px-2 py-0.5 text-[11px] font-semibold text-[#1e4d82]">
                +2 Dec
              </span>
            </div>
            <div className="mt-1 font-display text-[46px] font-bold leading-tight tabular-nums">
              {metrics.total}
            </div>
            <div className="text-xs text-[#315075]">
              Across {departments.length} departments
            </div>
          </div>
          <div className="mt-4">
            <SparkArea
              data={[8, 9, 9, 10, 11, 11, metrics.total]}
              stroke="#1e4d82"
              fill="rgba(30, 77, 130, 0.14)"
              height={34}
            />
          </div>
        </div>

        <div className="flex flex-col justify-between rounded-[24px] bg-[#d8f0dc] p-6 text-[#1b1a18]">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Present today</span>
              <span className="rounded-full bg-white/65 px-2 py-0.5 text-[11px] font-semibold text-[#1f6a33]">
                Live
              </span>
            </div>
            <div className="mt-1 font-display text-[46px] font-bold leading-tight tabular-nums">
              {metrics.presentCount}
            </div>
            <div className="text-xs text-[#2b5837]">
              {Math.round((metrics.presentCount / Math.max(metrics.total, 1)) * 100)}% checked in or WFH
            </div>
          </div>
          <div className="mt-4">
            <SparkBars
              data={[7, 9, 8, 10, 9, 11, metrics.presentCount]}
              color="#1f6a33"
              highlightColor="#1b1a18"
              height={34}
            />
          </div>
        </div>

        <div className="flex flex-col justify-between rounded-[24px] bg-[#ffd9d6] p-6 text-[#1b1a18]">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Absent / leave</span>
              <span className="rounded-full bg-white/65 px-2 py-0.5 text-[11px] font-semibold text-[#8f2d27]">
                Today
              </span>
            </div>
            <div className="mt-1 font-display text-[46px] font-bold leading-tight tabular-nums">
              {metrics.absentToday}
            </div>
            <div className="text-xs text-[#693632]">
              {metrics.onLeave} on approved leave
            </div>
          </div>
          <div className="mt-4">
            <SparkBars
              data={[3, 2, 4, 2, 1, 3, Math.max(1, metrics.absentToday)]}
              color="#8f2d27"
              highlightColor="#1b1a18"
              height={34}
            />
          </div>
        </div>

        <div className="flex flex-col justify-between rounded-[24px] bg-[#ffe7b3] p-6 text-[#1b1a18]">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Late / early</span>
              <span className="rounded-full bg-white/65 px-2 py-0.5 text-[11px] font-semibold text-[#8a5a00]">
                Dec
              </span>
            </div>
            <div className="mt-1 font-display text-[46px] font-bold leading-tight tabular-nums">
              {metrics.totalLate} / {metrics.totalEarly}
            </div>
            <div className="text-xs text-[#614a18]">
              Cumulative marks this month
            </div>
          </div>
          <div className="mt-4">
            <SparkArea
              data={[5, 8, 6, 9, 7, 10, metrics.totalLate]}
              stroke="#8a5a00"
              fill="rgba(138, 90, 0, 0.14)"
              height={34}
            />
          </div>
        </div>
      </section>

      {/* Attendance Overview Chart + Department Breakdown */}
      <section className="grid grid-cols-1 gap-4 xl:grid-cols-12">
        <div className="xl:col-span-8 rounded-[24px] border border-[#e7e4dc] bg-white p-6">
          <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="font-display text-xl font-bold text-[#1b1a18]">
                Attendance overview
              </h2>
              <p className="text-xs text-[#5c5952]">
                Daily breakdown of in-office, remote, late, and absent logs.
              </p>
            </div>
            <div className="inline-flex items-center gap-1 rounded-full border border-[#e7e4dc] bg-[#f7f6f3] p-1">
              {RANGE_OPTIONS.map((opt) => (
                <button
                  key={opt.id}
                  type="button"
                  onClick={() => setRange(opt.id)}
                  className={`rounded-full px-3.5 py-1 text-xs font-semibold transition ${
                    range === opt.id
                      ? "bg-[#1b1a18] text-white"
                      : "text-[#5c5952] hover:text-[#1b1a18]"
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>
          <AttendanceOverviewChart data={chartData} />
        </div>

        <div className="xl:col-span-4 rounded-[24px] border border-[#e7e4dc] bg-white p-6 flex flex-col">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-display text-xl font-bold text-[#1b1a18]">
              Departments
            </h2>
            <Link
              href="/employees"
              className="text-xs font-semibold text-[#9a3c00] hover:text-[#6e2b00]"
            >
              See all
            </Link>
          </div>
          <div className="flex-1 space-y-3">
            {departments.map((dept) => {
              const pct = Math.round((dept.count / Math.max(metrics.total, 1)) * 100);
              return (
                <Link
                  key={dept.name}
                  href={`/employees?department=${encodeURIComponent(dept.name)}`}
                  className="block rounded-[16px] bg-[#f7f6f3] p-3.5 transition hover:bg-[#ece9e1]"
                >
                  <div className="flex items-center justify-between gap-2 text-sm">
                    <span className="font-semibold text-[#1b1a18]">
                      {dept.name}
                    </span>
                    <span className="text-xs font-medium text-[#5c5952] tabular-nums">
                      {dept.count} people · {dept.avgRate}%
                    </span>
                  </div>
                  <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-white">
                    <div
                      className="h-full rounded-full bg-[#1b1a18]"
                      style={{ width: `${Math.max(18, pct * 2.2)}%` }}
                    />
                  </div>
                </Link>
              );
            })}
          </div>
        </div>
      </section>

      {/* Pending Approvals + Live Team Status */}
      <section className="grid grid-cols-1 gap-4 xl:grid-cols-12">
        <div className="xl:col-span-6 rounded-[24px] border border-[#e7e4dc] bg-white p-6">
          <div className="mb-4 flex items-center justify-between gap-2">
            <div>
              <h2 className="font-display text-xl font-bold text-[#1b1a18]">
                Pending approvals
              </h2>
              <p className="text-xs text-[#5c5952]">
                Approve or decline straight from the dashboard.
              </p>
            </div>
            <Link
              href="/requests"
              className="bento-pill inline-flex items-center gap-1 border border-[#e7e4dc] bg-[#f7f6f3] px-3 py-1.5 text-xs font-semibold text-[#1b1a18] hover:bg-[#eae7e0]"
            >
              Pipeline <ArrowUpRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          {pendingApprovals.length === 0 ? (
            <div className="rounded-[18px] bg-[#d8f0dc]/50 p-8 text-center text-sm font-medium text-[#1f6a33]">
              All requests have been reviewed!
            </div>
          ) : (
            <div className="space-y-2.5">
              {pendingApprovals.map((req) => (
                <div
                  key={req.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-[16px] bg-[#f7f6f3] p-4"
                >
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-sm font-semibold text-[#1b1a18]">
                        {req.employeeName}
                      </span>
                      <StatusPill
                        tone={req.priority === "urgent" ? "blush" : "amber"}
                      >
                        {req.type}
                      </StatusPill>
                    </div>
                    <p className="mt-1 truncate text-xs text-[#5c5952]">
                      {formatShortDate(req.startDate)} · {req.duration} —{" "}
                      {req.reason}
                    </p>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <button
                      type="button"
                      onClick={() => moveRequestStage(req.id, "approved")}
                      aria-label={`Approve ${req.employeeName}`}
                      className="flex h-9 w-9 items-center justify-center rounded-full bg-[#d8f0dc] text-[#1f6a33] transition hover:bg-[#1f6a33] hover:text-white"
                    >
                      <Check className="h-4 w-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => moveRequestStage(req.id, "declined")}
                      aria-label={`Decline ${req.employeeName}`}
                      className="flex h-9 w-9 items-center justify-center rounded-full bg-[#ffd9d6] text-[#8f2d27] transition hover:bg-[#c43b31] hover:text-white"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="xl:col-span-6 rounded-[24px] border border-[#e7e4dc] bg-white p-6">
          <div className="mb-4 flex items-center justify-between gap-2">
            <div>
              <h2 className="font-display text-xl font-bold text-[#1b1a18]">
                Recent check-ins
              </h2>
              <p className="text-xs text-[#5c5952]">
                Live roster status across all shifts.
              </p>
            </div>
            <Link
              href="/employees"
              className="bento-pill inline-flex items-center gap-1 border border-[#e7e4dc] bg-[#f7f6f3] px-3 py-1.5 text-xs font-semibold text-[#1b1a18] hover:bg-[#eae7e0]"
            >
              Directory <ArrowUpRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          <div className="space-y-2.5">
            {recentCheckIns.map((emp) => (
              <Link
                key={emp.id}
                href={`/employees?selected=${emp.id}`}
                className="flex items-center justify-between gap-3 rounded-[16px] bg-[#f7f6f3] px-4 py-3 transition hover:bg-[#ece9e1]"
              >
                <div className="flex min-w-0 items-center gap-3">
                  <AvatarBadge
                    name={emp.name}
                    tone={emp.avatarTone}
                    size="sm"
                    statusDot={emp.punchState}
                  />
                  <div className="min-w-0">
                    <div className="truncate text-sm font-semibold text-[#1b1a18]">
                      {emp.name}
                    </div>
                    <div className="truncate text-xs text-[#5c5952]">
                      {emp.role} · {emp.department}
                    </div>
                  </div>
                </div>
                <div className="shrink-0 text-right">
                  <StatusPill
                    tone={
                      emp.punchState === "in"
                        ? "mint"
                        : emp.punchState === "out"
                          ? "amber"
                          : "neutral"
                    }
                  >
                    {emp.punchState === "in"
                      ? `In ${emp.lastPunchIn ?? ""}`
                      : emp.punchState === "out"
                        ? `Out ${emp.lastPunchOut ?? ""}`
                        : "Idle"}
                  </StatusPill>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>
    </AppShell>
  );
}
