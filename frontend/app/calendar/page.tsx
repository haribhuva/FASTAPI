"use client";

import { useMemo, useState, type FormEvent } from "react";
import {
  CalendarPlus,
  ChevronLeft,
  ChevronRight,
  Trash2,
} from "lucide-react";
import { AppShell } from "@/components/bento/app-shell";
import {
  AvatarBadge,
  BentoDrawer,
  BentoInputLabel,
  BentoModal,
  StatusPill,
  BENTO_INPUT_CLASS,
} from "@/components/bento/primitives";
import { useWorkspace } from "@/lib/workspace-context";
import { STATUS_META, TODAY_ISO } from "@/lib/seed-data";
import type { AttendanceStatus, Holiday } from "@/lib/types";
import { formatDisplayDate } from "@/lib/utils";

const WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const MONTH_NAMES = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

export default function CalendarPage() {
  const { state, setAttendanceStatus, addHoliday, deleteHoliday } = useWorkspace();
  const [year, setYear] = useState(2026);
  const [month, setMonth] = useState(11); // December 2026
  const [selectedEmpId, setSelectedEmpId] = useState<string>("all");
  const [statusFilter, setStatusFilter] = useState<"all" | AttendanceStatus>("all");
  const [activeDate, setActiveDate] = useState<string | null>(null);
  const [holidayModalOpen, setHolidayModalOpen] = useState(false);

  const [holName, setHolName] = useState("");
  const [holDate, setHolDate] = useState("2026-12-24");
  const [holType, setHolType] = useState<Holiday["type"]>("Company");

  const monthPrefix = `${year}-${String(month + 1).padStart(2, "0")}`;
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const firstDow = new Date(year, month, 1).getDay();
  const leadingBlanks = (firstDow + 6) % 7;

  const holidayMap = useMemo(
    () => new Map(state.holidays.map((h) => [h.date, h])),
    [state.holidays]
  );

  const monthRecords = useMemo(() => {
    return state.attendance.filter((r) => {
      if (!r.date.startsWith(monthPrefix)) return false;
      if (selectedEmpId !== "all" && r.employeeId !== selectedEmpId) return false;
      if (statusFilter !== "all" && r.status !== statusFilter) return false;
      return true;
    });
  }, [state.attendance, monthPrefix, selectedEmpId, statusFilter]);

  const recordsByDate = useMemo(() => {
    const map = new Map<string, typeof monthRecords>();
    monthRecords.forEach((rec) => {
      const list = map.get(rec.date) ?? [];
      list.push(rec);
      map.set(rec.date, list);
    });
    return map;
  }, [monthRecords]);

  const summary = useMemo(() => {
    let present = 0;
    let wfh = 0;
    let late = 0;
    let absent = 0;
    let leave = 0;
    monthRecords.forEach((r) => {
      if (r.status === "present" || r.status === "half-day") present += 1;
      if (r.status === "wfh") wfh += 1;
      if (r.status === "late" || r.status === "half-late") late += 1;
      if (r.status === "absent") absent += 1;
      if (r.status === "leave") leave += 1;
    });
    return { present, wfh, late, absent, leave };
  }, [monthRecords]);

  function prevMonth() {
    if (month === 0) {
      setYear((y) => y - 1);
      setMonth(11);
    } else {
      setMonth((m) => m - 1);
    }
  }

  function nextMonth() {
    if (month === 11) {
      setYear((y) => y + 1);
      setMonth(0);
    } else {
      setMonth((m) => m + 1);
    }
  }

  function handleAddHoliday(e: FormEvent) {
    e.preventDefault();
    if (!holName.trim() || !holDate) return;
    addHoliday({ name: holName.trim(), date: holDate, type: holType });
    setHolName("");
    setHolidayModalOpen(false);
  }

  const activeDayRecords = activeDate ? recordsByDate.get(activeDate) ?? [] : [];
  const activeHoliday = activeDate ? holidayMap.get(activeDate) : undefined;
  const targetEmp =
    selectedEmpId !== "all"
      ? state.employees.find((e) => e.id === selectedEmpId)
      : state.employees[0];

  return (
    <AppShell
      headerLeft={
        <div>
          <div className="text-sm font-medium text-[#5c5952]">
            Shared attendance, shift &amp; holiday schedule
          </div>
          <h1 className="mt-1 font-display text-3xl sm:text-[34px] font-bold leading-tight tracking-tight text-[#1b1a18]">
            Calendar
          </h1>
        </div>
      }
      headerActions={
        <>
          <button
            type="button"
            onClick={() => {
              setYear(2026);
              setMonth(11);
            }}
            className="bento-pill min-h-[44px] border border-[#d6d3cc] bg-white px-[18px] text-sm font-medium text-[#1b1a18] hover:bg-[#f7f6f3]"
          >
            Today
          </button>
          <button
            type="button"
            onClick={() => setHolidayModalOpen(true)}
            className="bento-pill inline-flex min-h-[44px] items-center gap-2 bg-[#ff7a29] px-5 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
          >
            <CalendarPlus className="h-4 w-4" />
            Add holiday
          </button>
        </>
      }
    >
      {/* Controls Bento Bar */}
      <section className="flex flex-wrap items-center justify-between gap-3 rounded-[24px] border border-[#e7e4dc] bg-white p-4 animate-bento-in">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={prevMonth}
            aria-label="Previous month"
            className="flex h-9 w-9 items-center justify-center rounded-full border border-[#d6d3cc] bg-[#f7f6f3] text-[#1b1a18] hover:bg-[#e7e4dc]"
          >
            <ChevronLeft className="h-4 w-4" />
          </button>
          <h2 className="min-w-[160px] text-center font-display text-lg font-bold text-[#1b1a18]">
            {MONTH_NAMES[month]} {year}
          </h2>
          <button
            type="button"
            onClick={nextMonth}
            aria-label="Next month"
            className="flex h-9 w-9 items-center justify-center rounded-full border border-[#d6d3cc] bg-[#f7f6f3] text-[#1b1a18] hover:bg-[#e7e4dc]"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            aria-label="Filter by employee"
            value={selectedEmpId}
            onChange={(e) => setSelectedEmpId(e.target.value)}
            className="rounded-full border border-[#d6d3cc] bg-[#f7f6f3] px-4 py-2 text-xs font-semibold text-[#1b1a18] outline-none focus:border-[#1b1a18]"
          >
            <option value="all">All employees (Company view)</option>
            {state.employees.map((emp) => (
              <option key={emp.id} value={emp.id}>
                {emp.name} ({emp.department})
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by status"
            value={statusFilter}
            onChange={(e) =>
              setStatusFilter(e.target.value as "all" | AttendanceStatus)
            }
            className="rounded-full border border-[#d6d3cc] bg-[#f7f6f3] px-4 py-2 text-xs font-semibold text-[#1b1a18] outline-none focus:border-[#1b1a18]"
          >
            <option value="all">All statuses</option>
            {(Object.keys(STATUS_META) as AttendanceStatus[]).map((s) => (
              <option key={s} value={s}>
                {STATUS_META[s].label}
              </option>
            ))}
          </select>
        </div>
      </section>

      {/* Main Grid + Right Sidebar */}
      <section className="grid grid-cols-1 items-start gap-4 xl:grid-cols-12">
        <div className="xl:col-span-9 rounded-[24px] border border-[#e7e4dc] bg-white p-4 sm:p-6">
          <div className="mb-2 grid grid-cols-7 gap-1.5 text-center">
            {WEEKDAYS.map((day) => (
              <div
                key={day}
                className="py-1.5 text-[11px] font-semibold uppercase tracking-wider text-[#5c5952]"
              >
                {day}
              </div>
            ))}
          </div>

          <div className="grid grid-cols-7 gap-1.5 sm:gap-2">
            {Array.from({ length: leadingBlanks }).map((_, i) => (
              <div key={`b-${i}`} className="min-h-[78px] sm:min-h-[104px]" />
            ))}
            {Array.from({ length: daysInMonth }).map((_, idx) => {
              const n = idx + 1;
              const key = `${monthPrefix}-${String(n).padStart(2, "0")}`;
              const recs = recordsByDate.get(key) ?? [];
              const holiday = holidayMap.get(key);
              const isToday = key === TODAY_ISO;
              const dow = new Date(year, month, n).getDay();
              const isWeekend = dow === 0 || dow === 6;

              const singleRec = selectedEmpId !== "all" ? recs[0] : undefined;
              let cellBg = isWeekend ? "bg-[#faf9f7]" : "bg-[#f7f6f3]";
              if (holiday) cellBg = "bg-[#fff1e6]";
              else if (singleRec) cellBg = STATUS_META[singleRec.status].bg;

              const presentCnt = recs.filter(
                (r) => r.status === "present" || r.status === "wfh"
              ).length;
              const absentCnt = recs.filter(
                (r) => r.status === "absent" || r.status === "leave"
              ).length;
              const lateCnt = recs.filter(
                (r) => r.status === "late" || r.status === "half-late"
              ).length;

              return (
                <button
                  key={key}
                  type="button"
                  onClick={() => setActiveDate(key)}
                  className={`flex min-h-[78px] sm:min-h-[104px] flex-col justify-between rounded-[14px] p-2 text-left transition hover:scale-[1.015] hover:shadow-sm ${cellBg} ${
                    isToday
                      ? "border-2 border-[#1b1a18]"
                      : "border border-transparent hover:border-[#d6d3cc]"
                  }`}
                >
                  <div className="flex items-center justify-between gap-1">
                    <span className="text-xs sm:text-sm font-semibold text-[#1b1a18] tabular-nums">
                      {n}
                    </span>
                    {isToday && (
                      <span className="h-2 w-2 rounded-full bg-[#ff7a29]" />
                    )}
                  </div>

                  {holiday ? (
                    <div className="mt-1 rounded-lg bg-[#ff7a29]/15 px-1.5 py-0.5 text-[10px] font-semibold leading-tight text-[#9a3c00] line-clamp-2">
                      {holiday.name}
                    </div>
                  ) : selectedEmpId !== "all" && singleRec ? (
                    <div className="space-y-0.5">
                      <div
                        className={`text-[10px] sm:text-[11px] font-semibold ${
                          STATUS_META[singleRec.status].text
                        }`}
                      >
                        {STATUS_META[singleRec.status].shortLabel}
                      </div>
                      {singleRec.punchIn && (
                        <div className="hidden sm:block text-[10px] text-[#5c5952] tabular-nums">
                          {singleRec.punchIn}
                          {singleRec.punchOut ? `–${singleRec.punchOut}` : ""}
                        </div>
                      )}
                    </div>
                  ) : recs.length > 0 ? (
                    <div className="flex flex-wrap gap-1">
                      {presentCnt > 0 && (
                        <span className="rounded-full bg-[#d8f0dc] px-1.5 py-0.5 text-[9px] font-bold text-[#1f6a33] tabular-nums">
                          {presentCnt}P
                        </span>
                      )}
                      {lateCnt > 0 && (
                        <span className="rounded-full bg-[#ffe7b3] px-1.5 py-0.5 text-[9px] font-bold text-[#8a5a00] tabular-nums">
                          {lateCnt}L
                        </span>
                      )}
                      {absentCnt > 0 && (
                        <span className="rounded-full bg-[#ffd9d6] px-1.5 py-0.5 text-[9px] font-bold text-[#8f2d27] tabular-nums">
                          {absentCnt}A
                        </span>
                      )}
                    </div>
                  ) : null}
                </button>
              );
            })}
          </div>
        </div>

        {/* Right Sidebar */}
        <div className="xl:col-span-3 flex flex-col gap-4">
          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-5">
            <h3 className="font-display text-base font-bold text-[#1b1a18]">
              Month snapshot
            </h3>
            <p className="mt-0.5 text-xs text-[#5c5952]">
              {selectedEmpId === "all"
                ? "Aggregated employee-days"
                : targetEmp?.name}
            </p>
            <div className="mt-4 grid grid-cols-2 gap-2.5">
              <div className="rounded-[14px] bg-[#d8f0dc] p-3">
                <div className="text-[11px] font-medium text-[#1f6a33]">Present</div>
                <div className="font-display text-2xl font-bold tabular-nums">
                  {summary.present}
                </div>
              </div>
              <div className="rounded-[14px] bg-[#dce8f7] p-3">
                <div className="text-[11px] font-medium text-[#1e4d82]">Remote</div>
                <div className="font-display text-2xl font-bold tabular-nums">
                  {summary.wfh}
                </div>
              </div>
              <div className="rounded-[14px] bg-[#ffe7b3] p-3">
                <div className="text-[11px] font-medium text-[#8a5a00]">Late</div>
                <div className="font-display text-2xl font-bold tabular-nums">
                  {summary.late}
                </div>
              </div>
              <div className="rounded-[14px] bg-[#ffd9d6] p-3">
                <div className="text-[11px] font-medium text-[#8f2d27]">Absent</div>
                <div className="font-display text-2xl font-bold tabular-nums">
                  {summary.absent}
                </div>
              </div>
            </div>
          </div>

          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-5">
            <h3 className="font-display text-base font-bold text-[#1b1a18]">
              Holidays
            </h3>
            <div className="mt-3 space-y-2">
              {state.holidays.map((h) => (
                <div
                  key={h.id}
                  className="flex items-center justify-between gap-2 rounded-[14px] bg-[#f7f6f3] px-3 py-2.5"
                >
                  <div className="min-w-0">
                    <div className="truncate text-xs font-semibold text-[#1b1a18]">
                      {h.name}
                    </div>
                    <div className="text-[11px] text-[#5c5952]">
                      {formatDisplayDate(h.date)} · {h.type}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => deleteHoliday(h.id)}
                    aria-label={`Delete ${h.name}`}
                    className="rounded-full p-1 text-[#9a968e] hover:bg-[#ffd9d6] hover:text-[#8f2d27]"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-5">
            <h3 className="font-display text-base font-bold text-[#1b1a18]">
              Status legend
            </h3>
            <div className="mt-3 flex flex-wrap gap-1.5">
              {(Object.keys(STATUS_META) as AttendanceStatus[]).map((s) => (
                <span
                  key={s}
                  className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11px] font-medium ${STATUS_META[s].bg} ${STATUS_META[s].text}`}
                >
                  <span className={`h-1.5 w-1.5 rounded-full ${STATUS_META[s].dot}`} />
                  {STATUS_META[s].shortLabel}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Day Detail Drawer */}
      <BentoDrawer
        open={activeDate !== null}
        onClose={() => setActiveDate(null)}
        title={activeDate ? formatDisplayDate(activeDate) : "Day details"}
        subtitle={
          activeHoliday
            ? `Holiday · ${activeHoliday.name}`
            : `${activeDayRecords.length} attendance records`
        }
      >
        {activeHoliday && (
          <div className="rounded-[18px] bg-[#fff1e6] border border-[#ff7a29]/30 p-4 text-sm text-[#9a3c00]">
            <div className="font-semibold">{activeHoliday.name}</div>
            <div className="text-xs opacity-80">{activeHoliday.type} holiday</div>
          </div>
        )}

        {activeDate && selectedEmpId !== "all" && targetEmp && (
          <div className="rounded-[20px] bg-white p-4 border border-[#e7e4dc] space-y-3">
            <div className="text-xs font-semibold uppercase tracking-wide text-[#5c5952]">
              Update status for {targetEmp.name}
            </div>
            <div className="flex flex-wrap gap-1.5">
              {(["present", "wfh", "half-day", "late", "absent", "leave"] as AttendanceStatus[]).map(
                (s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => setAttendanceStatus(targetEmp.id, activeDate, s)}
                    className={`bento-pill px-3 py-1.5 text-xs font-semibold ${STATUS_META[s].bg} ${STATUS_META[s].text} hover:ring-2 hover:ring-[#1b1a18]`}
                  >
                    {STATUS_META[s].label}
                  </button>
                )
              )}
            </div>
          </div>
        )}

        <div className="space-y-2">
          {activeDayRecords.length === 0 ? (
            <div className="rounded-[18px] bg-white p-6 text-center text-sm text-[#5c5952]">
              No attendance logs recorded for this date.
            </div>
          ) : (
            activeDayRecords.map((rec) => {
              const emp = state.employees.find((e) => e.id === rec.employeeId);
              if (!emp) return null;
              return (
                <div
                  key={`${rec.employeeId}-${rec.date}`}
                  className="flex items-center justify-between gap-3 rounded-[16px] bg-white p-3.5 border border-[#e7e4dc]"
                >
                  <div className="flex items-center gap-2.5 min-w-0">
                    <AvatarBadge name={emp.name} tone={emp.avatarTone} size="sm" />
                    <div className="min-w-0">
                      <div className="truncate text-sm font-semibold text-[#1b1a18]">
                        {emp.name}
                      </div>
                      <div className="truncate text-xs text-[#5c5952]">
                        {rec.punchIn ? `In ${rec.punchIn}` : "No punch"}
                        {rec.punchOut ? ` · Out ${rec.punchOut}` : ""}
                      </div>
                    </div>
                  </div>
                  <StatusPill
                    tone={
                      rec.status === "present"
                        ? "mint"
                        : rec.status === "wfh"
                          ? "sky"
                          : rec.status === "absent"
                            ? "blush"
                            : rec.status === "late" || rec.status === "half-late"
                              ? "amber"
                              : rec.status === "holiday"
                                ? "orange"
                                : "neutral"
                    }
                  >
                    {STATUS_META[rec.status].shortLabel}
                  </StatusPill>
                </div>
              );
            })
          )}
        </div>
      </BentoDrawer>

      {/* Add Holiday Modal */}
      <BentoModal
        open={holidayModalOpen}
        onClose={() => setHolidayModalOpen(false)}
        title="Add holiday"
        subtitle="Adds the holiday to the calendar and employee dashboards."
      >
        <form onSubmit={handleAddHoliday} className="space-y-4">
          <div>
            <BentoInputLabel htmlFor="hol-name" required>
              Holiday name
            </BentoInputLabel>
            <input
              id="hol-name"
              required
              value={holName}
              onChange={(e) => setHolName(e.target.value)}
              placeholder="e.g. Company Retreat Day"
              className={BENTO_INPUT_CLASS}
            />
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <BentoInputLabel htmlFor="hol-date" required>
                Date
              </BentoInputLabel>
              <input
                id="hol-date"
                type="date"
                required
                value={holDate}
                onChange={(e) => setHolDate(e.target.value)}
                className={BENTO_INPUT_CLASS}
              />
            </div>
            <div>
              <BentoInputLabel htmlFor="hol-type">Type</BentoInputLabel>
              <select
                id="hol-type"
                value={holType}
                onChange={(e) => setHolType(e.target.value as Holiday["type"])}
                className={BENTO_INPUT_CLASS}
              >
                <option value="National">National</option>
                <option value="Company">Company</option>
                <option value="Optional">Optional</option>
              </select>
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setHolidayModalOpen(false)}
              className="bento-pill min-h-[42px] border border-[#d6d3cc] bg-white px-5 text-sm font-medium"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="bento-pill min-h-[42px] bg-[#ff7a29] px-6 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
            >
              Save holiday
            </button>
          </div>
        </form>
      </BentoModal>
    </AppShell>
  );
}
