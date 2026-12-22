"use client";

import { useMemo, useState, type FormEvent } from "react";
import Link from "next/link";
import {
  Calendar,
  ChevronRight,
  Plus,
  Trash2,
  ArrowUpRight,
  Sparkles,
} from "lucide-react";
import { AppShell } from "@/components/bento/app-shell";
import {
  BentoInputLabel,
  BentoModal,
  LiveClock,
  StatusPill,
  BENTO_INPUT_CLASS,
} from "@/components/bento/primitives";
import { SparkArea, SparkBars } from "@/components/bento/charts";
import { RequestModal } from "@/components/bento/request-modal";
import { useWorkspace } from "@/lib/workspace-context";
import { STATUS_META, TODAY_ISO } from "@/lib/seed-data";
import type { AttendanceStatus, RequestType } from "@/lib/types";
import { formatDisplayDate, formatShortDate } from "@/lib/utils";

const WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export default function EmployeeDashboardPage() {
  const {
    state,
    currentUser,
    togglePunch,
    addWaydtEntry,
    deleteWaydtEntry,
    setAttendanceStatus,
  } = useWorkspace();

  const [requestOpen, setRequestOpen] = useState(false);
  const [requestType, setRequestType] = useState<RequestType>("Annual Leave");
  const [holidaysOpen, setHolidaysOpen] = useState(false);
  const [waydtOpen, setWaydtOpen] = useState(false);
  const [waydtProject, setWaydtProject] = useState("Core Platform");
  const [waydtText, setWaydtText] = useState("");
  const [selectedDay, setSelectedDay] = useState<number | null>(null);

  const month = 11; // December 2026
  const year = 2026;
  const daysInMonth = 31;
  // Dec 1, 2026 is Tuesday -> Monday-first offset = 1
  const firstDow = new Date(year, month, 1).getDay();
  const leadingBlanks = (firstDow + 6) % 7;

  const myRecords = useMemo(() => {
    const map = new Map(
      state.attendance
        .filter((r) => r.employeeId === currentUser.id && r.date.startsWith("2026-12"))
        .map((r) => [Number(r.date.split("-")[2]), r])
    );
    return map;
  }, [state.attendance, currentUser.id]);

  const stats = useMemo(() => {
    let absent = 0;
    let halfDays = 0;
    let present = 0;
    myRecords.forEach((r) => {
      if (r.status === "absent") absent += 1;
      if (r.status === "half-day" || r.status === "half-late") halfDays += 1;
      if (r.status === "present" || r.status === "wfh") present += 1;
    });
    return { absent, halfDays, present };
  }, [myRecords]);

  const myTodayWaydt = useMemo(
    () =>
      state.waydt.filter(
        (w) => w.employeeId === currentUser.id && w.date === TODAY_ISO
      ),
    [state.waydt, currentUser.id]
  );

  const myExemptions = useMemo(
    () =>
      state.requests.filter(
        (r) =>
          r.employeeId === currentUser.id && r.type === "Punch Exemption"
      ),
    [state.requests, currentUser.id]
  );

  const policy = useMemo(
    () => state.policies.find((p) => p.level === currentUser.workLevel),
    [state.policies, currentUser.workLevel]
  );

  const lateLimit = policy?.monthlyLateLimit ?? 2;
  const firstName = currentUser.name.split(" ")[0];
  const isPunchedIn = currentUser.punchState === "in";
  const isPunchedOut = currentUser.punchState === "out";

  function handleWaydtSubmit(e: FormEvent) {
    e.preventDefault();
    if (!waydtText.trim()) return;
    const now = new Date();
    addWaydtEntry({
      employeeId: currentUser.id,
      date: TODAY_ISO,
      time: `${String(now.getHours()).padStart(2, "0")}:${String(
        now.getMinutes()
      ).padStart(2, "0")}`,
      project: waydtProject.trim() || "General",
      text: waydtText.trim(),
    });
    setWaydtText("");
    setWaydtOpen(false);
  }

  const selectedDateKey =
    selectedDay !== null
      ? `2026-12-${String(selectedDay).padStart(2, "0")}`
      : null;
  const selectedRecord = selectedDay !== null ? myRecords.get(selectedDay) : undefined;

  return (
    <AppShell
      headerLeft={
        <div>
          <div className="text-sm font-medium text-[#5c5952]">
            Tuesday, 22 December 2026
          </div>
          <h1 className="mt-1 font-display text-3xl sm:text-[34px] font-bold leading-tight tracking-tight text-[#1b1a18]">
            Good morning, {firstName}
          </h1>
        </div>
      }
      headerActions={
        <>
          <button
            type="button"
            onClick={() => setHolidaysOpen(true)}
            className="bento-pill min-h-[44px] border border-[#d6d3cc] bg-white px-[18px] text-sm font-medium text-[#1b1a18] hover:bg-[#f7f6f3]"
          >
            Holidays
          </button>
          <button
            type="button"
            onClick={() => {
              setRequestType("Annual Leave");
              setRequestOpen(true);
            }}
            className="bento-pill min-h-[44px] border border-[#d6d3cc] bg-white px-[18px] text-sm font-medium text-[#1b1a18] hover:bg-[#f7f6f3]"
          >
            Request leave
          </button>
        </>
      }
    >
      {/* Top Bento Row — directly modeled on A · Bento grid-html */}
      <section className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4 animate-bento-in">
        {/* Dark Punch Hero Card */}
        <div className="md:col-span-2 flex flex-wrap items-center justify-between gap-6 rounded-[24px] bg-[#1b1a18] p-7 text-white">
          <div className="space-y-1">
            <div className="flex items-center gap-2 text-sm text-[#c9c6bf]">
              <span
                className={`h-2 w-2 rounded-full ${
                  isPunchedIn
                    ? "bg-[#5bd17a] animate-pulse"
                    : isPunchedOut
                      ? "bg-[#ffe7b3]"
                      : "bg-[#c9c6bf]"
                }`}
              />
              {isPunchedIn
                ? "Currently punched in"
                : isPunchedOut
                  ? "Shift completed for today"
                  : "Not punched in yet"}
            </div>
            <div className="font-display text-[52px] font-bold leading-none tracking-tight">
              <LiveClock />
            </div>
            <div className="pt-1 text-sm text-[#c9c6bf] tabular-nums">
              In {currentUser.lastPunchIn ?? "—"} · Out{" "}
              {currentUser.lastPunchOut ?? "—"}
            </div>
          </div>

          <button
            type="button"
            onClick={() => togglePunch(currentUser.id)}
            className={`bento-pill min-h-[64px] px-10 text-lg font-semibold ${
              isPunchedIn
                ? "bg-white text-[#1b1a18] hover:bg-[#f3f2ef]"
                : "bg-[#ff7a29] text-[#1b1a18] hover:bg-[#f26b17]"
            }`}
          >
            {isPunchedIn ? "Punch out" : isPunchedOut ? "Punch in again" : "Punch in"}
          </button>
        </div>

        {/* Absent Days KPI Card */}
        <div className="flex flex-col justify-between rounded-[24px] bg-[#ffd9d6] p-6 text-[#1b1a18] transition hover:brightness-[0.98]">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-[#1b1a18]">
                Absent days
              </span>
              <span className="rounded-full bg-white/60 px-2 py-0.5 text-[11px] font-semibold text-[#8f2d27]">
                Dec
              </span>
            </div>
            <div className="mt-1 font-display text-[52px] font-bold leading-tight tabular-nums">
              {stats.absent}
            </div>
            <div className="text-sm text-[#5c3633]">
              plus {stats.halfDays} half {stats.halfDays === 1 ? "day" : "days"}
            </div>
          </div>
          <div className="mt-3">
            <SparkBars
              data={[2, 3, 2, 1, 3, stats.absent > 5 ? 4 : 2, stats.absent]}
              color="#8f2d27"
              highlightColor="#1b1a18"
              height={28}
            />
          </div>
        </div>

        {/* Late / Early KPI Card */}
        <div className="flex flex-col justify-between rounded-[24px] bg-[#ffe7b3] p-6 text-[#1b1a18] transition hover:brightness-[0.98]">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-[#1b1a18]">
                Late / early
              </span>
              <span className="rounded-full bg-white/60 px-2 py-0.5 text-[11px] font-semibold text-[#8a5a00]">
                {currentUser.lateCount >= lateLimit ? "Limit hit" : "On track"}
              </span>
            </div>
            <div className="mt-1 font-display text-[52px] font-bold leading-tight tabular-nums">
              {currentUser.lateCount} / {lateLimit}
            </div>
            <div className="text-sm text-[#614a18]">
              {currentUser.lateCount >= lateLimit
                ? "Limit reached this month"
                : `${lateLimit - currentUser.lateCount} remaining this month`}
            </div>
          </div>
          <div className="mt-3">
            <SparkArea
              data={[0, 1, 1, 2, 1, currentUser.lateCount]}
              stroke="#8a5a00"
              fill="rgba(138, 90, 0, 0.14)"
              height={28}
            />
          </div>
        </div>
      </section>

      {/* Main Split Bento Area */}
      <section className="grid grid-cols-1 items-start gap-4 xl:grid-cols-12">
        {/* Monthly Calendar Bento Card */}
        <div className="xl:col-span-8 rounded-[24px] border border-[#e7e4dc] bg-white p-5 sm:p-6">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="font-display text-lg font-bold text-[#1b1a18]">
                December 2026
              </h2>
              <p className="text-xs text-[#5c5952]">
                Click any date to inspect punch log or update status.
              </p>
            </div>
            <Link
              href="/calendar"
              className="bento-pill inline-flex items-center gap-1 border border-[#e7e4dc] bg-[#f7f6f3] px-3.5 py-1.5 text-xs font-semibold text-[#1b1a18] hover:bg-[#eae7e0]"
            >
              Full calendar <ArrowUpRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          <div className="mb-2 grid grid-cols-7 gap-1.5 text-center">
            {WEEKDAYS.map((day) => (
              <div
                key={day}
                className="py-1 text-[11px] font-semibold uppercase tracking-wider text-[#5c5952]"
              >
                {day}
              </div>
            ))}
          </div>

          <div className="grid grid-cols-7 gap-1.5">
            {Array.from({ length: leadingBlanks }).map((_, i) => (
              <div key={`blank-${i}`} className="min-h-[72px] sm:min-h-[82px]" />
            ))}
            {Array.from({ length: daysInMonth }).map((_, idx) => {
              const n = idx + 1;
              const rec = myRecords.get(n);
              const isToday = n === 22;
              const isWeekend =
                new Date(year, month, n).getDay() === 0 ||
                new Date(year, month, n).getDay() === 6;

              let cellBg = isWeekend ? "bg-[#faf9f7]" : "bg-[#f7f6f3]";
              let label = isWeekend ? "" : "";
              let labelColor = "text-[#5c5952]";
              if (rec) {
                const meta = STATUS_META[rec.status];
                cellBg = meta.bg;
                label = meta.shortLabel;
                labelColor = meta.text;
              }
              if (isToday && !rec) {
                cellBg = "bg-white";
              }

              return (
                <button
                  key={n}
                  type="button"
                  onClick={() => setSelectedDay(n)}
                  className={`min-h-[72px] sm:min-h-[82px] rounded-[14px] p-2 text-left transition hover:scale-[1.02] hover:shadow-sm ${cellBg} ${
                    isToday
                      ? "border-2 border-[#1b1a18]"
                      : "border border-transparent hover:border-[#d6d3cc]"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-[#1b1a18] tabular-nums">
                      {n}
                    </span>
                    {isToday && (
                      <span className="hidden sm:inline rounded-full bg-[#1b1a18] px-1.5 py-0.5 text-[9px] font-bold uppercase text-white">
                        Today
                      </span>
                    )}
                  </div>
                  {label && (
                    <div
                      className={`mt-2 text-[11px] font-medium leading-tight ${labelColor}`}
                    >
                      {label}
                    </div>
                  )}
                  {rec?.punchIn && (
                    <div className="mt-0.5 hidden sm:block text-[10px] text-[#5c5952] tabular-nums">
                      {rec.punchIn}
                    </div>
                  )}
                </button>
              );
            })}
          </div>

          <div className="mt-4 flex flex-wrap gap-2 border-t border-[#e7e4dc] pt-4">
            {(["present", "wfh", "absent", "half-late", "holiday"] as AttendanceStatus[]).map(
              (status) => (
                <span
                  key={status}
                  className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11px] font-medium ${STATUS_META[status].bg} ${STATUS_META[status].text}`}
                >
                  <span className={`h-1.5 w-1.5 rounded-full ${STATUS_META[status].dot}`} />
                  {STATUS_META[status].label}
                </span>
              )
            )}
          </div>
        </div>

        {/* Right Side Stack — faithful to A · Bento grid-html */}
        <div className="xl:col-span-4 flex flex-col gap-4">
          {/* Today's WAYDT */}
          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-6">
            <div className="flex items-center justify-between gap-2">
              <h2 className="font-display text-lg font-bold text-[#1b1a18]">
                Today&apos;s WAYDT
              </h2>
              <span className="text-xs font-medium text-[#5c5952]">
                {myTodayWaydt.length} logged
              </span>
            </div>

            {myTodayWaydt.length === 0 ? (
              <p className="mt-2 mb-4 text-sm text-[#5c5952]">
                No entries logged today.
              </p>
            ) : (
              <div className="mt-3 mb-4 space-y-2.5">
                {myTodayWaydt.map((entry) => (
                  <div
                    key={entry.id}
                    className="group rounded-[14px] bg-[#f7f6f3] p-3 text-sm"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="rounded-full bg-white px-2 py-0.5 text-[11px] font-semibold text-[#9a3c00] border border-[#e7e4dc]">
                        {entry.project}
                      </span>
                      <div className="flex items-center gap-1.5">
                        <span className="text-[11px] text-[#5c5952] tabular-nums">
                          {entry.time}
                        </span>
                        <button
                          type="button"
                          onClick={() => deleteWaydtEntry(entry.id)}
                          aria-label="Delete entry"
                          className="rounded-full p-1 text-[#9a968e] opacity-70 hover:bg-[#ffd9d6] hover:text-[#8f2d27] hover:opacity-100"
                        >
                          <Trash2 className="h-3 w-3" />
                        </button>
                      </div>
                    </div>
                    <p className="mt-1.5 text-xs leading-relaxed text-[#1b1a18]">
                      {entry.text}
                    </p>
                  </div>
                ))}
              </div>
            )}

            <button
              type="button"
              onClick={() => setWaydtOpen(true)}
              className="bento-pill inline-flex min-h-[44px] items-center gap-1.5 border border-[#1b1a18] bg-white px-[18px] text-sm font-medium text-[#1b1a18] hover:bg-[#1b1a18] hover:text-white"
            >
              <Plus className="h-4 w-4" />
              Add entry
            </button>
          </div>

          {/* Leave Balance */}
          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-6">
            <div className="flex items-center justify-between gap-2">
              <h2 className="font-display text-lg font-bold text-[#1b1a18]">
                Leave balance
              </h2>
              <StatusPill
                tone={currentUser.workLevel === "Unassigned" ? "amber" : "mint"}
              >
                {currentUser.workLevel}
              </StatusPill>
            </div>

            {currentUser.workLevel === "Unassigned" ? (
              <div className="mt-2.5 space-y-3">
                <p className="text-sm leading-relaxed text-[#5c5952]">
                  No work level assigned yet. Ask an admin to set your shift and
                  leave balance.
                </p>
                <Link
                  href={`/employees?selected=${currentUser.id}`}
                  className="inline-flex items-center gap-1 text-xs font-semibold text-[#9a3c00] hover:text-[#6e2b00]"
                >
                  Assign in Admin Directory <ChevronRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            ) : (
              <div className="mt-4 space-y-3">
                {(
                  [
                    {
                      label: "Annual leave",
                      val: currentUser.leaveBalance.annual,
                      total: currentUser.leaveTotal.annual,
                      bar: "bg-[#1b1a18]",
                    },
                    {
                      label: "Sick leave",
                      val: currentUser.leaveBalance.sick,
                      total: currentUser.leaveTotal.sick,
                      bar: "bg-[#ff7a29]",
                    },
                    {
                      label: "Casual leave",
                      val: currentUser.leaveBalance.casual,
                      total: currentUser.leaveTotal.casual,
                      bar: "bg-[#1f6a33]",
                    },
                  ] as const
                ).map((item) => {
                  const pct = item.total
                    ? Math.round((item.val / item.total) * 100)
                    : 0;
                  return (
                    <div key={item.label}>
                      <div className="mb-1 flex items-center justify-between text-xs">
                        <span className="font-medium text-[#5c5952]">
                          {item.label}
                        </span>
                        <span className="font-semibold text-[#1b1a18] tabular-nums">
                          {item.val} / {item.total} days
                        </span>
                      </div>
                      <div className="h-2 w-full overflow-hidden rounded-full bg-[#f3f2ef]">
                        <div
                          className={`h-full rounded-full ${item.bar} transition-all duration-300`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Exemptions */}
          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-6">
            <h2 className="font-display text-lg font-bold text-[#1b1a18]">
              Exemptions
            </h2>
            {myExemptions.length === 0 ? (
              <p className="mt-2 text-sm text-[#5c5952]">
                No punch corrections requested this month.
              </p>
            ) : (
              <div className="mt-3 space-y-2">
                {myExemptions.map((req) => (
                  <div
                    key={req.id}
                    className="rounded-[14px] bg-[#f7f6f3] p-3 text-xs"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-[#1b1a18]">
                        {formatShortDate(req.startDate)}
                      </span>
                      <StatusPill
                        tone={
                          req.stage === "approved"
                            ? "mint"
                            : req.stage === "declined"
                              ? "blush"
                              : "amber"
                        }
                      >
                        {req.stage}
                      </StatusPill>
                    </div>
                    <p className="mt-1 text-[#5c5952]">{req.reason}</p>
                  </div>
                ))}
              </div>
            )}
            <button
              type="button"
              onClick={() => {
                setRequestType("Punch Exemption");
                setRequestOpen(true);
              }}
              className="mt-4 inline-flex items-center gap-1 text-xs font-semibold text-[#9a3c00] hover:text-[#6e2b00]"
            >
              Request punch correction <ChevronRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </section>

      {/* Modals */}
      <RequestModal
        open={requestOpen}
        onClose={() => setRequestOpen(false)}
        defaultType={requestType}
      />

      <BentoModal
        open={waydtOpen}
        onClose={() => setWaydtOpen(false)}
        title="Add WAYDT entry"
        subtitle="Log what you are doing today for your team snapshot."
      >
        <form onSubmit={handleWaydtSubmit} className="space-y-4">
          <div>
            <BentoInputLabel htmlFor="waydt-proj">Project / Area</BentoInputLabel>
            <input
              id="waydt-proj"
              value={waydtProject}
              onChange={(e) => setWaydtProject(e.target.value)}
              className={BENTO_INPUT_CLASS}
              placeholder="e.g. Frontend v2, API, Hiring"
            />
          </div>
          <div>
            <BentoInputLabel htmlFor="waydt-text" required>
              What did you work on?
            </BentoInputLabel>
            <textarea
              id="waydt-text"
              rows={3}
              required
              value={waydtText}
              onChange={(e) => setWaydtText(e.target.value)}
              className={BENTO_INPUT_CLASS}
              placeholder="Built the new Bento dashboard calendar view..."
            />
          </div>
          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={() => setWaydtOpen(false)}
              className="bento-pill min-h-[42px] border border-[#d6d3cc] bg-white px-5 text-sm font-medium"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="bento-pill min-h-[42px] bg-[#ff7a29] px-6 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
            >
              Save entry
            </button>
          </div>
        </form>
      </BentoModal>

      <BentoModal
        open={holidaysOpen}
        onClose={() => setHolidaysOpen(false)}
        title="Upcoming holidays"
        subtitle="Company & national holidays synced with the team calendar."
      >
        <div className="space-y-2.5">
          {state.holidays.map((hol) => (
            <div
              key={hol.id}
              className="flex items-center justify-between rounded-[16px] bg-[#f7f6f3] p-4"
            >
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-[12px] bg-[#ff7a29]/15 text-[#9a3c00]">
                  <Calendar className="h-4 w-4" />
                </div>
                <div>
                  <div className="text-sm font-semibold text-[#1b1a18]">
                    {hol.name}
                  </div>
                  <div className="text-xs text-[#5c5952]">
                    {formatDisplayDate(hol.date)}
                  </div>
                </div>
              </div>
              <StatusPill tone={hol.type === "National" ? "orange" : "neutral"}>
                {hol.type}
              </StatusPill>
            </div>
          ))}
        </div>
      </BentoModal>

      <BentoModal
        open={selectedDay !== null}
        onClose={() => setSelectedDay(null)}
        title={selectedDateKey ? formatDisplayDate(selectedDateKey) : "Day detail"}
        subtitle={`${currentUser.name} · Attendance record`}
      >
        {selectedDateKey && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-[16px] bg-[#f7f6f3] p-4">
                <div className="text-xs text-[#5c5952]">Punch In</div>
                <div className="mt-1 font-display text-2xl font-bold tabular-nums">
                  {selectedRecord?.punchIn ?? "—"}
                </div>
              </div>
              <div className="rounded-[16px] bg-[#f7f6f3] p-4">
                <div className="text-xs text-[#5c5952]">Punch Out</div>
                <div className="mt-1 font-display text-2xl font-bold tabular-nums">
                  {selectedRecord?.punchOut ?? "—"}
                </div>
              </div>
            </div>

            {selectedRecord?.note && (
              <div className="flex items-center gap-2 rounded-[14px] bg-[#f7f6f3] px-3.5 py-2.5 text-xs text-[#5c5952]">
                <Sparkles className="h-3.5 w-3.5 text-[#9a3c00]" />
                {selectedRecord.note}
              </div>
            )}

            <div>
              <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-[#5c5952]">
                Quick update status
              </div>
              <div className="flex flex-wrap gap-2">
                {(["present", "wfh", "half-day", "late", "absent", "leave"] as AttendanceStatus[]).map(
                  (status) => (
                    <button
                      key={status}
                      type="button"
                      onClick={() => {
                        setAttendanceStatus(currentUser.id, selectedDateKey, status);
                        setSelectedDay(null);
                      }}
                      className={`bento-pill px-3.5 py-1.5 text-xs font-semibold border ${
                        selectedRecord?.status === status
                          ? "border-[#1b1a18] bg-[#1b1a18] text-white"
                          : `${STATUS_META[status].bg} ${STATUS_META[status].text} border-transparent hover:border-[#1b1a18]/30`
                      }`}
                    >
                      {STATUS_META[status].label}
                    </button>
                  )
                )}
              </div>
            </div>
          </div>
        )}
      </BentoModal>
    </AppShell>
  );
}
