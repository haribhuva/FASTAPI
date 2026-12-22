"use client";

import { useState, type FormEvent } from "react";
import { CalendarPlus, Clock, Plus, RotateCcw, Trash2 } from "lucide-react";
import { AppShell } from "@/components/bento/app-shell";
import {
  BentoInputLabel,
  StatusPill,
  BENTO_INPUT_CLASS,
} from "@/components/bento/primitives";
import { useWorkspace } from "@/lib/workspace-context";
import type { Holiday } from "@/lib/types";
import { formatDisplayDate } from "@/lib/utils";

export default function SettingsPage() {
  const {
    state,
    updatePolicy,
    addShift,
    deleteShift,
    addHoliday,
    deleteHoliday,
    resetDemoData,
  } = useWorkspace();

  const [shiftName, setShiftName] = useState("");
  const [shiftStart, setShiftStart] = useState("09:00");
  const [shiftEnd, setShiftEnd] = useState("18:00");
  const [grace, setGrace] = useState(15);

  const [holName, setHolName] = useState("");
  const [holDate, setHolDate] = useState("2027-02-15");
  const [holType, setHolType] = useState<Holiday["type"]>("Company");

  function handleAddShift(e: FormEvent) {
    e.preventDefault();
    if (!shiftName.trim()) return;
    addShift({
      name: `${shiftName.trim()} (${shiftStart} – ${shiftEnd})`,
      startTime: shiftStart,
      endTime: shiftEnd,
      graceMinutes: Number(grace) || 15,
    });
    setShiftName("");
  }

  function handleAddHoliday(e: FormEvent) {
    e.preventDefault();
    if (!holName.trim() || !holDate) return;
    addHoliday({ name: holName.trim(), date: holDate, type: holType });
    setHolName("");
  }

  return (
    <AppShell
      headerLeft={
        <div>
          <div className="text-sm font-medium text-[#5c5952]">
            Policies, shift presets, holidays &amp; workspace data
          </div>
          <h1 className="mt-1 font-display text-3xl sm:text-[34px] font-bold leading-tight tracking-tight text-[#1b1a18]">
            Settings
          </h1>
        </div>
      }
      headerActions={
        <button
          type="button"
          onClick={resetDemoData}
          className="bento-pill inline-flex min-h-[44px] items-center gap-2 border border-[#f4c0bc] bg-[#ffd9d6] px-5 text-sm font-semibold text-[#8f2d27] hover:bg-[#f6c4bf]"
        >
          <RotateCcw className="h-4 w-4" />
          Reset demo data
        </button>
      }
    >
      {/* Work Level Policies */}
      <section className="rounded-[24px] border border-[#e7e4dc] bg-white p-6 animate-bento-in">
        <div className="mb-4">
          <h2 className="font-display text-xl font-bold text-[#1b1a18]">
            Work level &amp; leave policies
          </h2>
          <p className="text-xs text-[#5c5952]">
            Edit default annual, sick, casual leave allowances and monthly late
            limits. Applied when onboarding or reassigning work levels.
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-[#e7e4dc] text-[11px] font-semibold uppercase tracking-wider text-[#5c5952]">
              <tr>
                <th className="py-3 pr-4">Level</th>
                <th className="px-3 py-3">Role band</th>
                <th className="px-3 py-3">Annual</th>
                <th className="px-3 py-3">Sick</th>
                <th className="px-3 py-3">Casual</th>
                <th className="px-3 py-3">Late limit / mo</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#f3f2ef]">
              {state.policies.map((pol) => (
                <tr key={pol.level}>
                  <td className="py-3 pr-4">
                    <StatusPill tone="ink">{pol.level}</StatusPill>
                  </td>
                  <td className="px-3 py-3 font-medium text-[#1b1a18]">
                    {pol.label}
                  </td>
                  {(["annual", "sick", "casual", "monthlyLateLimit"] as const).map(
                    (field) => (
                      <td key={field} className="px-3 py-3">
                        <input
                          type="number"
                          min={0}
                          max={60}
                          aria-label={`${pol.level} ${field}`}
                          value={pol[field]}
                          onChange={(e) =>
                            updatePolicy(pol.level, {
                              [field]: Math.max(0, Number(e.target.value) || 0),
                            })
                          }
                          className="w-20 rounded-[12px] border border-[#d6d3cc] bg-[#f7f6f3] px-3 py-1.5 text-sm font-semibold tabular-nums text-[#1b1a18] outline-none focus:border-[#1b1a18] focus:bg-white"
                        />
                      </td>
                    )
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Shifts + Holidays */}
      <section className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        {/* Shifts */}
        <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-[#1b1a18]">
                Shift presets
              </h2>
              <p className="text-xs text-[#5c5952]">
                Schedules available in onboarding and employee profiles.
              </p>
            </div>
            <span className="flex h-10 w-10 items-center justify-center rounded-full bg-[#ffe7b3] text-[#8a5a00]">
              <Clock className="h-4 w-4" />
            </span>
          </div>

          <div className="space-y-2">
            {state.shifts.map((shift) => (
              <div
                key={shift.id}
                className="flex items-center justify-between gap-3 rounded-[16px] bg-[#f7f6f3] px-4 py-3"
              >
                <div>
                  <div className="text-sm font-semibold text-[#1b1a18]">
                    {shift.name}
                  </div>
                  <div className="text-xs text-[#5c5952]">
                    {shift.graceMinutes} min grace period
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => deleteShift(shift.id)}
                  aria-label={`Delete ${shift.name}`}
                  className="rounded-full p-1.5 text-[#9a968e] hover:bg-[#ffd9d6] hover:text-[#8f2d27]"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>

          <form
            onSubmit={handleAddShift}
            className="rounded-[18px] border border-dashed border-[#d6d3cc] p-4 space-y-3"
          >
            <div className="text-xs font-semibold uppercase tracking-wide text-[#5c5952]">
              Add shift
            </div>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <input
                value={shiftName}
                onChange={(e) => setShiftName(e.target.value)}
                placeholder="Shift label (e.g. Noon)"
                className={BENTO_INPUT_CLASS}
                required
              />
              <input
                type="number"
                min={0}
                max={60}
                value={grace}
                onChange={(e) => setGrace(Number(e.target.value))}
                placeholder="Grace mins"
                className={BENTO_INPUT_CLASS}
              />
              <input
                type="time"
                value={shiftStart}
                onChange={(e) => setShiftStart(e.target.value)}
                className={BENTO_INPUT_CLASS}
              />
              <input
                type="time"
                value={shiftEnd}
                onChange={(e) => setShiftEnd(e.target.value)}
                className={BENTO_INPUT_CLASS}
              />
            </div>
            <button
              type="submit"
              className="bento-pill inline-flex min-h-[42px] items-center gap-1.5 bg-[#1b1a18] px-5 text-xs font-semibold text-white hover:bg-[#2f2d29]"
            >
              <Plus className="h-3.5 w-3.5" /> Add shift
            </button>
          </form>
        </div>

        {/* Holidays */}
        <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-display text-xl font-bold text-[#1b1a18]">
                Office holidays
              </h2>
              <p className="text-xs text-[#5c5952]">
                Synced immediately across calendar and employee views.
              </p>
            </div>
            <span className="flex h-10 w-10 items-center justify-center rounded-full bg-[#ff7a29]/18 text-[#9a3c00]">
              <CalendarPlus className="h-4 w-4" />
            </span>
          </div>

          <div className="space-y-2 max-h-64 overflow-y-auto">
            {state.holidays.map((hol) => (
              <div
                key={hol.id}
                className="flex items-center justify-between gap-3 rounded-[16px] bg-[#f7f6f3] px-4 py-3"
              >
                <div>
                  <div className="text-sm font-semibold text-[#1b1a18]">
                    {hol.name}
                  </div>
                  <div className="text-xs text-[#5c5952]">
                    {formatDisplayDate(hol.date)} · {hol.type}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => deleteHoliday(hol.id)}
                  aria-label={`Delete ${hol.name}`}
                  className="rounded-full p-1.5 text-[#9a968e] hover:bg-[#ffd9d6] hover:text-[#8f2d27]"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>

          <form
            onSubmit={handleAddHoliday}
            className="rounded-[18px] border border-dashed border-[#d6d3cc] p-4 space-y-3"
          >
            <div className="text-xs font-semibold uppercase tracking-wide text-[#5c5952]">
              Add holiday
            </div>
            <div>
              <BentoInputLabel htmlFor="set-hol-name">Name</BentoInputLabel>
              <input
                id="set-hol-name"
                value={holName}
                onChange={(e) => setHolName(e.target.value)}
                placeholder="e.g. Founders Day"
                className={BENTO_INPUT_CLASS}
                required
              />
            </div>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <input
                type="date"
                value={holDate}
                onChange={(e) => setHolDate(e.target.value)}
                className={BENTO_INPUT_CLASS}
                required
              />
              <select
                value={holType}
                onChange={(e) => setHolType(e.target.value as Holiday["type"])}
                className={BENTO_INPUT_CLASS}
              >
                <option value="National">National</option>
                <option value="Company">Company</option>
                <option value="Optional">Optional</option>
              </select>
            </div>
            <button
              type="submit"
              className="bento-pill inline-flex min-h-[42px] items-center gap-1.5 bg-[#ff7a29] px-5 text-xs font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
            >
              <Plus className="h-3.5 w-3.5" /> Add holiday
            </button>
          </form>
        </div>
      </section>
    </AppShell>
  );
}
