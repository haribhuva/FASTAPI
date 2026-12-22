"use client";

import { useMemo, useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, CheckCircle2, MapPin, UserPlus } from "lucide-react";
import { AppShell } from "@/components/bento/app-shell";
import {
  AvatarBadge,
  BentoInputLabel,
  StatusPill,
  BENTO_INPUT_CLASS,
} from "@/components/bento/primitives";
import { useWorkspace } from "@/lib/workspace-context";
import type {
  AvatarTone,
  Department,
  EmployeeStatus,
  WorkLevel,
} from "@/lib/types";
import { TODAY_ISO } from "@/lib/seed-data";

const DEPARTMENTS: Department[] = [
  "Engineering",
  "Product",
  "Design",
  "Operations",
  "People",
  "Sales",
];

const AVATAR_TONES: { id: AvatarTone; swatch: string; label: string }[] = [
  { id: "orange", swatch: "bg-[#ff7a29]", label: "Orange" },
  { id: "ink", swatch: "bg-[#1b1a18]", label: "Ink" },
  { id: "blush", swatch: "bg-[#ffd9d6]", label: "Blush" },
  { id: "amber", swatch: "bg-[#ffe7b3]", label: "Amber" },
  { id: "mint", swatch: "bg-[#d8f0dc]", label: "Mint" },
  { id: "sky", swatch: "bg-[#dce8f7]", label: "Sky" },
];

export default function AddEmployeePage() {
  const router = useRouter();
  const { state, addEmployee } = useWorkspace();

  const nextCode = useMemo(
    () => `EMP-${1001 + state.employees.length}`,
    [state.employees.length]
  );

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [role, setRole] = useState("");
  const [department, setDepartment] = useState<Department>("Engineering");
  const [location, setLocation] = useState("Bengaluru, IN");
  const [manager, setManager] = useState("Meera Nair");
  const [employmentType, setEmploymentType] = useState<
    "Full-time" | "Part-time" | "Contract"
  >("Full-time");
  const [status, setStatus] = useState<EmployeeStatus>("Onboarding");
  const [joinDate, setJoinDate] = useState(TODAY_ISO);
  const [workLevel, setWorkLevel] = useState<WorkLevel>("L2");
  const [shift, setShift] = useState(
    state.shifts[1]?.name ?? "General (09:30 – 18:30)"
  );
  const [avatarTone, setAvatarTone] = useState<AvatarTone>("orange");
  const [error, setError] = useState("");

  const policy = useMemo(
    () => state.policies.find((p) => p.level === workLevel),
    [state.policies, workLevel]
  );

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!name.trim() || !email.trim() || !role.trim()) {
      setError("Full name, email, and job title are required.");
      return;
    }
    setError("");
    const created = addEmployee({
      code: nextCode,
      name: name.trim(),
      email: email.trim(),
      phone: phone.trim() || "+91 98000 00000",
      role: role.trim(),
      department,
      location: location.trim() || "Remote",
      manager: manager.trim() || "Arjun Rao",
      employmentType,
      status,
      joinDate,
      workLevel,
      shift,
      avatarTone,
      leaveBalance: {
        annual: policy?.annual ?? 0,
        sick: policy?.sick ?? 0,
        casual: policy?.casual ?? 0,
      },
      leaveTotal: {
        annual: policy?.annual ?? 0,
        sick: policy?.sick ?? 0,
        casual: policy?.casual ?? 0,
      },
    });
    router.push(`/employees?selected=${created.id}`);
  }

  return (
    <AppShell
      headerLeft={
        <div>
          <Link
            href="/employees"
            className="inline-flex items-center gap-1 text-xs font-semibold text-[#5c5952] hover:text-[#1b1a18]"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> Back to directory
          </Link>
          <h1 className="mt-1 font-display text-3xl sm:text-[34px] font-bold leading-tight tracking-tight text-[#1b1a18]">
            Add new employee
          </h1>
        </div>
      }
    >
      <form
        onSubmit={handleSubmit}
        className="grid grid-cols-1 items-start gap-4 xl:grid-cols-12 animate-bento-in"
      >
        {/* Left Form Sections */}
        <div className="xl:col-span-8 flex flex-col gap-4">
          {/* Personal Details */}
          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-6 space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="font-display text-lg font-bold text-[#1b1a18]">
                  Personal information
                </h2>
                <p className="text-xs text-[#5c5952]">
                  Identity and contact details for the employee profile.
                </p>
              </div>
              <StatusPill tone="neutral">{nextCode}</StatusPill>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <BentoInputLabel htmlFor="emp-name" required>
                  Full name
                </BentoInputLabel>
                <input
                  id="emp-name"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Aarav Mehta"
                  className={BENTO_INPUT_CLASS}
                />
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-email" required>
                  Work email
                </BentoInputLabel>
                <input
                  id="emp-email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="aarav.mehta@workgrid.io"
                  className={BENTO_INPUT_CLASS}
                />
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-phone">Phone</BentoInputLabel>
                <input
                  id="emp-phone"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  placeholder="+91 98200 11223"
                  className={BENTO_INPUT_CLASS}
                />
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-location">Location</BentoInputLabel>
                <input
                  id="emp-location"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="Bengaluru, IN"
                  className={BENTO_INPUT_CLASS}
                />
              </div>
            </div>

            <div>
              <span className="mb-2 block text-xs font-semibold uppercase tracking-wide text-[#5c5952]">
                Avatar accent
              </span>
              <div className="flex flex-wrap gap-2">
                {AVATAR_TONES.map((tone) => (
                  <button
                    key={tone.id}
                    type="button"
                    onClick={() => setAvatarTone(tone.id)}
                    className={`bento-pill inline-flex items-center gap-2 border px-3 py-1.5 text-xs font-medium ${
                      avatarTone === tone.id
                        ? "border-[#1b1a18] bg-[#f7f6f3] text-[#1b1a18]"
                        : "border-[#e7e4dc] bg-white text-[#5c5952] hover:border-[#d6d3cc]"
                    }`}
                  >
                    <span className={`h-3.5 w-3.5 rounded-full ${tone.swatch}`} />
                    {tone.label}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Role & Department */}
          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-6 space-y-4">
            <div>
              <h2 className="font-display text-lg font-bold text-[#1b1a18]">
                Role &amp; placement
              </h2>
              <p className="text-xs text-[#5c5952]">
                Assign team, reporting manager, and onboarding status.
              </p>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <BentoInputLabel htmlFor="emp-role" required>
                  Job title
                </BentoInputLabel>
                <input
                  id="emp-role"
                  required
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  placeholder="e.g. Frontend Engineer"
                  className={BENTO_INPUT_CLASS}
                />
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-dept">Department</BentoInputLabel>
                <select
                  id="emp-dept"
                  value={department}
                  onChange={(e) => setDepartment(e.target.value as Department)}
                  className={BENTO_INPUT_CLASS}
                >
                  {DEPARTMENTS.map((d) => (
                    <option key={d} value={d}>
                      {d}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-manager">Manager</BentoInputLabel>
                <input
                  id="emp-manager"
                  value={manager}
                  onChange={(e) => setManager(e.target.value)}
                  className={BENTO_INPUT_CLASS}
                />
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-type">
                  Employment type
                </BentoInputLabel>
                <select
                  id="emp-type"
                  value={employmentType}
                  onChange={(e) =>
                    setEmploymentType(
                      e.target.value as "Full-time" | "Part-time" | "Contract"
                    )
                  }
                  className={BENTO_INPUT_CLASS}
                >
                  <option value="Full-time">Full-time</option>
                  <option value="Part-time">Part-time</option>
                  <option value="Contract">Contract</option>
                </select>
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-status">Status</BentoInputLabel>
                <select
                  id="emp-status"
                  value={status}
                  onChange={(e) => setStatus(e.target.value as EmployeeStatus)}
                  className={BENTO_INPUT_CLASS}
                >
                  <option value="Onboarding">Onboarding</option>
                  <option value="Active">Active</option>
                  <option value="On Leave">On Leave</option>
                </select>
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-join">Join date</BentoInputLabel>
                <input
                  id="emp-join"
                  type="date"
                  value={joinDate}
                  onChange={(e) => setJoinDate(e.target.value)}
                  className={BENTO_INPUT_CLASS}
                />
              </div>
            </div>
          </div>

          {/* Shift & Work Level */}
          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-6 space-y-4">
            <div>
              <h2 className="font-display text-lg font-bold text-[#1b1a18]">
                Shift &amp; leave policy
              </h2>
              <p className="text-xs text-[#5c5952]">
                Leave quotas are populated automatically from your work level
                settings.
              </p>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <BentoInputLabel htmlFor="emp-shift">Shift preset</BentoInputLabel>
                <select
                  id="emp-shift"
                  value={shift}
                  onChange={(e) => setShift(e.target.value)}
                  className={BENTO_INPUT_CLASS}
                >
                  {state.shifts.map((s) => (
                    <option key={s.id} value={s.name}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <BentoInputLabel htmlFor="emp-level">Work level</BentoInputLabel>
                <select
                  id="emp-level"
                  value={workLevel}
                  onChange={(e) => setWorkLevel(e.target.value as WorkLevel)}
                  className={BENTO_INPUT_CLASS}
                >
                  <option value="Unassigned">Unassigned (assign later)</option>
                  {state.policies.map((p) => (
                    <option key={p.level} value={p.level}>
                      {p.level} — {p.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-3 pt-1">
              <div className="rounded-[16px] bg-[#d8f0dc] p-4">
                <div className="text-xs font-medium text-[#1f6a33]">Annual</div>
                <div className="mt-1 font-display text-3xl font-bold tabular-nums">
                  {policy?.annual ?? 0}
                </div>
                <div className="text-[11px] text-[#2b5837]">days / year</div>
              </div>
              <div className="rounded-[16px] bg-[#ffe7b3] p-4">
                <div className="text-xs font-medium text-[#8a5a00]">Sick</div>
                <div className="mt-1 font-display text-3xl font-bold tabular-nums">
                  {policy?.sick ?? 0}
                </div>
                <div className="text-[11px] text-[#614a18]">days / year</div>
              </div>
              <div className="rounded-[16px] bg-[#dce8f7] p-4">
                <div className="text-xs font-medium text-[#1e4d82]">Casual</div>
                <div className="mt-1 font-display text-3xl font-bold tabular-nums">
                  {policy?.casual ?? 0}
                </div>
                <div className="text-[11px] text-[#315075]">days / year</div>
              </div>
            </div>
          </div>

          {error && (
            <div className="rounded-[16px] border border-[#f4c0bc] bg-[#ffd9d6] px-4 py-3 text-sm font-medium text-[#8f2d27]">
              {error}
            </div>
          )}

          <div className="flex flex-wrap items-center justify-end gap-2">
            <Link
              href="/employees"
              className="bento-pill inline-flex min-h-[48px] items-center border border-[#d6d3cc] bg-white px-6 text-sm font-medium text-[#1b1a18] hover:bg-[#f7f6f3]"
            >
              Cancel
            </Link>
            <button
              type="submit"
              className="bento-pill inline-flex min-h-[48px] items-center gap-2 bg-[#ff7a29] px-7 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
            >
              <UserPlus className="h-4 w-4" />
              Create employee
            </button>
          </div>
        </div>

        {/* Right Live Preview Bento Card */}
        <div className="xl:col-span-4 xl:sticky xl:top-6 flex flex-col gap-4">
          <div className="rounded-[24px] bg-[#1b1a18] p-6 text-white">
            <div className="text-xs font-medium text-[#c9c6bf]">
              Live card preview
            </div>
            <div className="mt-4 flex items-center gap-3.5">
              <AvatarBadge
                name={name || "New Hire"}
                tone={avatarTone}
                size="xl"
              />
              <div className="min-w-0">
                <div className="truncate font-display text-xl font-bold">
                  {name || "Aarav Mehta"}
                </div>
                <div className="truncate text-sm text-[#c9c6bf]">
                  {role || "Job title"}
                </div>
                <div className="mt-1 font-mono text-[11px] text-[#ff7a29]">
                  {nextCode}
                </div>
              </div>
            </div>

            <div className="mt-5 grid grid-cols-2 gap-2.5">
              <div className="rounded-[14px] bg-white/10 p-3">
                <div className="text-[11px] text-[#c9c6bf]">Department</div>
                <div className="mt-0.5 text-sm font-semibold">{department}</div>
              </div>
              <div className="rounded-[14px] bg-white/10 p-3">
                <div className="text-[11px] text-[#c9c6bf]">Work level</div>
                <div className="mt-0.5 text-sm font-semibold">{workLevel}</div>
              </div>
            </div>

            <div className="mt-4 flex items-center justify-between border-t border-white/10 pt-3.5 text-xs text-[#c9c6bf]">
              <span className="inline-flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5" />
                {location || "Location"}
              </span>
              <span className="rounded-full bg-[#ff7a29] px-2.5 py-0.5 text-[11px] font-semibold text-[#1b1a18]">
                {status}
              </span>
            </div>
          </div>

          <div className="rounded-[24px] border border-[#e7e4dc] bg-white p-5 space-y-2.5">
            <h3 className="font-display text-base font-bold text-[#1b1a18]">
              Onboarding checklist
            </h3>
            {[
              "Profile added to team directory",
              "Shift schedule & grace period synced",
              "Leave quota initialized from policy",
              "Visible inside Attendance Calendar",
            ].map((step) => (
              <div
                key={step}
                className="flex items-center gap-2 text-xs text-[#5c5952]"
              >
                <CheckCircle2 className="h-4 w-4 shrink-0 text-[#1f6a33]" />
                {step}
              </div>
            ))}
          </div>
        </div>
      </form>
    </AppShell>
  );
}
