"use client";

import { Suspense, useMemo, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import {
  Download,
  LayoutGrid,
  List,
  Mail,
  MapPin,
  Phone,
  Search,
  Trash2,
  UserPlus,
} from "lucide-react";
import { AppShell } from "@/components/bento/app-shell";
import {
  AvatarBadge,
  BentoDrawer,
  StatusPill,
} from "@/components/bento/primitives";
import { useWorkspace } from "@/lib/workspace-context";
import type { Department, EmployeeStatus, WorkLevel } from "@/lib/types";
import { exportToCsv, formatDisplayDate } from "@/lib/utils";

const DEPARTMENTS: ("All" | Department)[] = [
  "All",
  "Engineering",
  "Product",
  "Design",
  "Operations",
  "People",
  "Sales",
];

const STATUSES: ("All" | EmployeeStatus)[] = [
  "All",
  "Active",
  "On Leave",
  "Onboarding",
  "Inactive",
];

function EmployeesContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const {
    state,
    assignWorkLevel,
    updateEmployee,
    deleteEmployee,
    togglePunch,
    notify,
  } = useWorkspace();

  const paramDept = searchParams.get("department") as Department | null;
  const paramSelected = searchParams.get("selected");

  const [query, setQuery] = useState("");
  const [department, setDepartment] = useState<"All" | Department>(() =>
    paramDept && DEPARTMENTS.includes(paramDept) ? paramDept : "All"
  );
  const [statusFilter, setStatusFilter] = useState<"All" | EmployeeStatus>("All");
  const [viewMode, setViewMode] = useState<"grid" | "table">("grid");
  const [selectedId, setSelectedId] = useState<string | null>(paramSelected);

  function closeDrawer() {
    setSelectedId(null);
    if (paramSelected) {
      router.replace("/employees", { scroll: false });
    }
  }

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return state.employees.filter((emp) => {
      if (department !== "All" && emp.department !== department) return false;
      if (statusFilter !== "All" && emp.status !== statusFilter) return false;
      if (
        q &&
        !emp.name.toLowerCase().includes(q) &&
        !emp.email.toLowerCase().includes(q) &&
        !emp.role.toLowerCase().includes(q) &&
        !emp.code.toLowerCase().includes(q)
      ) {
        return false;
      }
      return true;
    });
  }, [state.employees, query, department, statusFilter]);

  const counts = useMemo(() => {
    return {
      total: state.employees.length,
      active: state.employees.filter((e) => e.status === "Active").length,
      onLeave: state.employees.filter((e) => e.status === "On Leave").length,
      onboarding: state.employees.filter((e) => e.status === "Onboarding").length,
    };
  }, [state.employees]);

  const selectedEmp = useMemo(
    () => state.employees.find((e) => e.id === selectedId) ?? null,
    [state.employees, selectedId]
  );

  function handleExport() {
    exportToCsv(
      "workgrid-employees.csv",
      filtered.map((e) => ({
        Code: e.code,
        Name: e.name,
        Email: e.email,
        Role: e.role,
        Department: e.department,
        Location: e.location,
        WorkLevel: e.workLevel,
        Shift: e.shift,
        Status: e.status,
        AttendanceRate: `${e.attendanceRate}%`,
      }))
    );
    notify(`Exported ${filtered.length} employee records`);
  }

  function statusTone(status: EmployeeStatus) {
    if (status === "Active") return "mint" as const;
    if (status === "On Leave") return "amber" as const;
    if (status === "Onboarding") return "sky" as const;
    return "blush" as const;
  }

  return (
    <AppShell
      headerLeft={
        <div>
          <div className="text-sm font-medium text-[#5c5952]">
            {filtered.length} of {state.employees.length} people shown
          </div>
          <h1 className="mt-1 font-display text-3xl sm:text-[34px] font-bold leading-tight tracking-tight text-[#1b1a18]">
            Employees directory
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
            Export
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
      {/* Top KPI Strip */}
      <section className="grid grid-cols-2 gap-4 lg:grid-cols-4 animate-bento-in">
        <div className="rounded-[24px] bg-[#1b1a18] p-5 text-white">
          <div className="text-xs text-[#c9c6bf]">Total roster</div>
          <div className="mt-1 font-display text-4xl font-bold tabular-nums">
            {counts.total}
          </div>
        </div>
        <div className="rounded-[24px] bg-[#d8f0dc] p-5 text-[#1b1a18]">
          <div className="text-xs font-medium text-[#1f6a33]">Active</div>
          <div className="mt-1 font-display text-4xl font-bold tabular-nums">
            {counts.active}
          </div>
        </div>
        <div className="rounded-[24px] bg-[#ffe7b3] p-5 text-[#1b1a18]">
          <div className="text-xs font-medium text-[#8a5a00]">On leave</div>
          <div className="mt-1 font-display text-4xl font-bold tabular-nums">
            {counts.onLeave}
          </div>
        </div>
        <div className="rounded-[24px] bg-[#dce8f7] p-5 text-[#1b1a18]">
          <div className="text-xs font-medium text-[#1e4d82]">Onboarding</div>
          <div className="mt-1 font-display text-4xl font-bold tabular-nums">
            {counts.onboarding}
          </div>
        </div>
      </section>

      {/* Filter & View Bar */}
      <section className="flex flex-col gap-3 rounded-[24px] border border-[#e7e4dc] bg-white p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="relative w-full sm:w-80">
            <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#9a968e]" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search name, role, email, or ID..."
              className="w-full rounded-full border border-[#d6d3cc] bg-[#f7f6f3] py-2.5 pl-10 pr-4 text-sm text-[#1b1a18] placeholder:text-[#9a968e] outline-none focus:border-[#1b1a18] focus:bg-white"
            />
          </div>

          <div className="flex items-center gap-2">
            <select
              aria-label="Filter by status"
              value={statusFilter}
              onChange={(e) =>
                setStatusFilter(e.target.value as "All" | EmployeeStatus)
              }
              className="rounded-full border border-[#d6d3cc] bg-[#f7f6f3] px-4 py-2 text-xs font-semibold text-[#1b1a18] outline-none"
            >
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s === "All" ? "All statuses" : s}
                </option>
              ))}
            </select>

            <div className="inline-flex rounded-full border border-[#e7e4dc] bg-[#f7f6f3] p-1">
              <button
                type="button"
                onClick={() => setViewMode("grid")}
                aria-label="Grid view"
                className={`flex h-8 w-8 items-center justify-center rounded-full transition ${
                  viewMode === "grid"
                    ? "bg-[#1b1a18] text-white"
                    : "text-[#5c5952] hover:text-[#1b1a18]"
                }`}
              >
                <LayoutGrid className="h-4 w-4" />
              </button>
              <button
                type="button"
                onClick={() => setViewMode("table")}
                aria-label="Table view"
                className={`flex h-8 w-8 items-center justify-center rounded-full transition ${
                  viewMode === "table"
                    ? "bg-[#1b1a18] text-white"
                    : "text-[#5c5952] hover:text-[#1b1a18]"
                }`}
              >
                <List className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {DEPARTMENTS.map((dept) => (
            <button
              key={dept}
              type="button"
              onClick={() => setDepartment(dept)}
              className={`bento-pill px-3.5 py-1.5 text-xs font-semibold transition ${
                department === dept
                  ? "bg-[#1b1a18] text-white"
                  : "bg-[#f7f6f3] text-[#5c5952] hover:bg-[#e7e4dc] hover:text-[#1b1a18]"
              }`}
            >
              {dept}
            </button>
          ))}
        </div>
      </section>

      {/* Grid or Table View */}
      {filtered.length === 0 ? (
        <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-12 text-center">
          <p className="font-display text-lg font-bold text-[#1b1a18]">
            No matching employees
          </p>
          <p className="mt-1 text-sm text-[#5c5952]">
            Try clearing filters or add a new team member.
          </p>
        </div>
      ) : viewMode === "grid" ? (
        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {filtered.map((emp) => (
            <button
              key={emp.id}
              type="button"
              onClick={() => setSelectedId(emp.id)}
              className="bento-card bento-card-hover p-5 text-left flex flex-col justify-between gap-4"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-3 min-w-0">
                  <AvatarBadge
                    name={emp.name}
                    tone={emp.avatarTone}
                    size="lg"
                    statusDot={emp.punchState}
                  />
                  <div className="min-w-0">
                    <div className="truncate font-display text-base font-bold text-[#1b1a18]">
                      {emp.name}
                    </div>
                    <div className="truncate text-xs text-[#5c5952]">
                      {emp.role}
                    </div>
                    <div className="mt-0.5 text-[11px] font-mono text-[#9a968e]">
                      {emp.code}
                    </div>
                  </div>
                </div>
                <StatusPill tone={statusTone(emp.status)}>
                  {emp.status}
                </StatusPill>
              </div>

              <div className="grid grid-cols-3 gap-2 rounded-[16px] bg-[#f7f6f3] p-3 text-center">
                <div>
                  <div className="text-[10px] font-medium uppercase tracking-wide text-[#5c5952]">
                    Dept
                  </div>
                  <div className="mt-0.5 truncate text-xs font-semibold text-[#1b1a18]">
                    {emp.department}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] font-medium uppercase tracking-wide text-[#5c5952]">
                    Level
                  </div>
                  <div className="mt-0.5 text-xs font-semibold text-[#1b1a18]">
                    {emp.workLevel === "Unassigned" ? "—" : emp.workLevel}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] font-medium uppercase tracking-wide text-[#5c5952]">
                    Rate
                  </div>
                  <div className="mt-0.5 text-xs font-semibold text-[#1b1a18] tabular-nums">
                    {emp.attendanceRate}%
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-between text-xs text-[#5c5952]">
                <span className="inline-flex items-center gap-1 truncate">
                  <MapPin className="h-3.5 w-3.5 shrink-0" />
                  {emp.location}
                </span>
                <span className="font-semibold text-[#9a3c00]">
                  View profile
                </span>
              </div>
            </button>
          ))}
        </section>
      ) : (
        <section className="overflow-hidden rounded-[24px] border border-[#e7e4dc] bg-white">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-[#e7e4dc] bg-[#f7f6f3] text-[11px] font-semibold uppercase tracking-wider text-[#5c5952]">
                <tr>
                  <th className="px-5 py-3.5">Employee</th>
                  <th className="px-4 py-3.5">Department</th>
                  <th className="px-4 py-3.5">Level</th>
                  <th className="px-4 py-3.5">Shift</th>
                  <th className="px-4 py-3.5">Attendance</th>
                  <th className="px-4 py-3.5">Status</th>
                  <th className="px-5 py-3.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#f3f2ef]">
                {filtered.map((emp) => (
                  <tr
                    key={emp.id}
                    onClick={() => setSelectedId(emp.id)}
                    className="cursor-pointer transition hover:bg-[#f7f6f3]/70"
                  >
                    <td className="px-5 py-3.5">
                      <div className="flex items-center gap-3">
                        <AvatarBadge
                          name={emp.name}
                          tone={emp.avatarTone}
                          size="sm"
                          statusDot={emp.punchState}
                        />
                        <div>
                          <div className="font-semibold text-[#1b1a18]">
                            {emp.name}
                          </div>
                          <div className="text-xs text-[#5c5952]">
                            {emp.role} · {emp.code}
                          </div>
                        </div>
                      </div>
                    </td>
                    <td className="px-4 py-3.5 text-[#1b1a18]">
                      {emp.department}
                    </td>
                    <td className="px-4 py-3.5">
                      <span
                        className={`text-xs font-semibold ${
                          emp.workLevel === "Unassigned"
                            ? "text-[#9a3c00]"
                            : "text-[#1b1a18]"
                        }`}
                      >
                        {emp.workLevel}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-xs text-[#5c5952]">
                      {emp.shift}
                    </td>
                    <td className="px-4 py-3.5 font-semibold tabular-nums text-[#1b1a18]">
                      {emp.attendanceRate}%
                    </td>
                    <td className="px-4 py-3.5">
                      <StatusPill tone={statusTone(emp.status)}>
                        {emp.status}
                      </StatusPill>
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      <span className="text-xs font-semibold text-[#9a3c00]">
                        Manage
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Employee Detail Slide-Over Drawer */}
      <BentoDrawer
        open={selectedEmp !== null}
        onClose={closeDrawer}
        title={selectedEmp?.name ?? "Employee"}
        subtitle={selectedEmp ? `${selectedEmp.code} · ${selectedEmp.role}` : undefined}
      >
        {selectedEmp && (
          <>
            <div className="rounded-[22px] bg-[#1b1a18] p-5 text-white flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <AvatarBadge
                  name={selectedEmp.name}
                  tone={selectedEmp.avatarTone}
                  size="xl"
                  statusDot={selectedEmp.punchState}
                />
                <div>
                  <div className="font-display text-lg font-bold">
                    {selectedEmp.name}
                  </div>
                  <div className="text-xs text-[#c9c6bf]">
                    {selectedEmp.department} · Joined{" "}
                    {formatDisplayDate(selectedEmp.joinDate)}
                  </div>
                  <div className="mt-2">
                    <button
                      type="button"
                      onClick={() => togglePunch(selectedEmp.id)}
                      className="bento-pill bg-[#ff7a29] px-3.5 py-1 text-xs font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
                    >
                      {selectedEmp.punchState === "in"
                        ? "Punch out now"
                        : "Punch in now"}
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <div className="rounded-[20px] border border-[#e7e4dc] bg-white p-4 space-y-2.5 text-sm">
              <div className="flex items-center gap-2.5 text-[#1b1a18]">
                <Mail className="h-4 w-4 text-[#5c5952]" />
                {selectedEmp.email}
              </div>
              <div className="flex items-center gap-2.5 text-[#1b1a18]">
                <Phone className="h-4 w-4 text-[#5c5952]" />
                {selectedEmp.phone}
              </div>
              <div className="flex items-center gap-2.5 text-[#1b1a18]">
                <MapPin className="h-4 w-4 text-[#5c5952]" />
                {selectedEmp.location} · Reports to {selectedEmp.manager}
              </div>
            </div>

            {/* Assign Work Level & Shift */}
            <div className="rounded-[20px] border border-[#e7e4dc] bg-white p-4 space-y-3">
              <div>
                <div className="text-xs font-semibold uppercase tracking-wide text-[#5c5952]">
                  Work level (syncs leave balance)
                </div>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {(["Unassigned", "L1", "L2", "L3", "L4", "L5"] as WorkLevel[]).map(
                    (lvl) => (
                      <button
                        key={lvl}
                        type="button"
                        onClick={() => assignWorkLevel(selectedEmp.id, lvl)}
                        className={`bento-pill px-3 py-1.5 text-xs font-semibold ${
                          selectedEmp.workLevel === lvl
                            ? "bg-[#1b1a18] text-white"
                            : "bg-[#f7f6f3] text-[#5c5952] hover:bg-[#e7e4dc]"
                        }`}
                      >
                        {lvl}
                      </button>
                    )
                  )}
                </div>
              </div>

              <div>
                <div className="text-xs font-semibold uppercase tracking-wide text-[#5c5952] mb-1.5">
                  Employment status
                </div>
                <select
                  value={selectedEmp.status}
                  onChange={(e) =>
                    updateEmployee(selectedEmp.id, {
                      status: e.target.value as EmployeeStatus,
                    })
                  }
                  className="w-full rounded-[14px] border border-[#d6d3cc] bg-[#f7f6f3] px-3 py-2 text-sm text-[#1b1a18] outline-none"
                >
                  <option value="Active">Active</option>
                  <option value="On Leave">On Leave</option>
                  <option value="Onboarding">Onboarding</option>
                  <option value="Inactive">Inactive</option>
                </select>
              </div>

              <div>
                <div className="text-xs font-semibold uppercase tracking-wide text-[#5c5952] mb-1.5">
                  Assigned shift
                </div>
                <select
                  value={selectedEmp.shift}
                  onChange={(e) =>
                    updateEmployee(selectedEmp.id, { shift: e.target.value })
                  }
                  className="w-full rounded-[14px] border border-[#d6d3cc] bg-[#f7f6f3] px-3 py-2 text-sm text-[#1b1a18] outline-none"
                >
                  {state.shifts.map((sh) => (
                    <option key={sh.id} value={sh.name}>
                      {sh.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Leave Balances */}
            <div className="grid grid-cols-3 gap-2.5">
              <div className="rounded-[18px] bg-[#d8f0dc] p-3.5 text-center">
                <div className="text-[11px] font-medium text-[#1f6a33]">Annual</div>
                <div className="mt-0.5 font-display text-2xl font-bold tabular-nums">
                  {selectedEmp.leaveBalance.annual}
                </div>
              </div>
              <div className="rounded-[18px] bg-[#ffe7b3] p-3.5 text-center">
                <div className="text-[11px] font-medium text-[#8a5a00]">Sick</div>
                <div className="mt-0.5 font-display text-2xl font-bold tabular-nums">
                  {selectedEmp.leaveBalance.sick}
                </div>
              </div>
              <div className="rounded-[18px] bg-[#dce8f7] p-3.5 text-center">
                <div className="text-[11px] font-medium text-[#1e4d82]">Casual</div>
                <div className="mt-0.5 font-display text-2xl font-bold tabular-nums">
                  {selectedEmp.leaveBalance.casual}
                </div>
              </div>
            </div>

            <button
              type="button"
              onClick={() => {
                deleteEmployee(selectedEmp.id);
                closeDrawer();
              }}
              disabled={state.employees.length <= 1}
              className="bento-pill flex min-h-[44px] w-full items-center justify-center gap-2 border border-[#f4c0bc] bg-[#ffd9d6] px-4 text-sm font-semibold text-[#8f2d27] hover:bg-[#f6c4bf] disabled:opacity-50"
            >
              <Trash2 className="h-4 w-4" />
              Remove employee
            </button>
          </>
        )}
      </BentoDrawer>
    </AppShell>
  );
}

export default function EmployeesPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-[#f3f2ef] p-8 text-sm text-[#5c5952]">
          Loading directory...
        </div>
      }
    >
      <EmployeesContent />
    </Suspense>
  );
}
