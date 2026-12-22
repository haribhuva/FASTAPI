"use client";

import { useMemo, useState, type FormEvent } from "react";
import { BentoInputLabel, BentoModal, BENTO_INPUT_CLASS } from "./primitives";
import { useWorkspace } from "@/lib/workspace-context";
import type { RequestType } from "@/lib/types";
import { TODAY_ISO } from "@/lib/seed-data";

const REQUEST_TYPES: RequestType[] = [
  "Annual Leave",
  "Sick Leave",
  "Punch Exemption",
  "WFH Request",
  "Half Day",
];

function RequestModalForm({
  onClose,
  defaultType,
}: {
  onClose: () => void;
  defaultType: RequestType;
}) {
  const { state, currentUser, addRequest } = useWorkspace();
  const [employeeId, setEmployeeId] = useState(currentUser.id);
  const [type, setType] = useState<RequestType>(defaultType);
  const [startDate, setStartDate] = useState(
    defaultType === "Punch Exemption" ? TODAY_ISO : "2026-12-28"
  );
  const [endDate, setEndDate] = useState(
    defaultType === "Punch Exemption" ? TODAY_ISO : "2026-12-29"
  );
  const [reason, setReason] = useState("");
  const [priority, setPriority] = useState<"normal" | "urgent">("normal");
  const [error, setError] = useState("");

  const duration = useMemo(() => {
    if (type === "Punch Exemption") return "1 punch";
    if (type === "Half Day") return "0.5 day";
    const s = new Date(`${startDate}T00:00:00`);
    const e = new Date(`${endDate}T00:00:00`);
    if (Number.isNaN(s.getTime()) || Number.isNaN(e.getTime()) || e < s) {
      return "—";
    }
    const days = Math.round((e.getTime() - s.getTime()) / (1000 * 60 * 60 * 24)) + 1;
    return `${days} ${days === 1 ? "day" : "days"}`;
  }, [type, startDate, endDate]);

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!reason.trim()) {
      setError("Please add a brief reason for this request.");
      return;
    }
    if (endDate < startDate) {
      setError("End date cannot be before start date.");
      return;
    }
    const emp = state.employees.find((e) => e.id === employeeId) ?? currentUser;
    addRequest({
      employeeId: emp.id,
      employeeName: emp.name,
      department: emp.department,
      type,
      startDate,
      endDate,
      duration,
      reason: reason.trim(),
      priority,
    });
    onClose();
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <BentoInputLabel htmlFor="req-employee">Employee</BentoInputLabel>
          <select
            id="req-employee"
            value={employeeId}
            onChange={(e) => setEmployeeId(e.target.value)}
            className={BENTO_INPUT_CLASS}
          >
            {state.employees.map((emp) => (
              <option key={emp.id} value={emp.id}>
                {emp.name} ({emp.department})
              </option>
            ))}
          </select>
        </div>
        <div>
          <BentoInputLabel htmlFor="req-type">Request type</BentoInputLabel>
          <select
            id="req-type"
            value={type}
            onChange={(e) => setType(e.target.value as RequestType)}
            className={BENTO_INPUT_CLASS}
          >
            {REQUEST_TYPES.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div>
          <BentoInputLabel htmlFor="req-start" required>
            Start date
          </BentoInputLabel>
          <input
            id="req-start"
            type="date"
            value={startDate}
            onChange={(e) => {
              setStartDate(e.target.value);
              if (e.target.value > endDate) setEndDate(e.target.value);
            }}
            className={BENTO_INPUT_CLASS}
            required
          />
        </div>
        <div>
          <BentoInputLabel htmlFor="req-end" required>
            End date
          </BentoInputLabel>
          <input
            id="req-end"
            type="date"
            value={endDate}
            min={startDate}
            onChange={(e) => setEndDate(e.target.value)}
            className={BENTO_INPUT_CLASS}
            required
          />
        </div>
        <div>
          <BentoInputLabel htmlFor="req-duration">Duration</BentoInputLabel>
          <div
            id="req-duration"
            className="flex h-[42px] items-center rounded-[14px] border border-[#e7e4dc] bg-[#f7f6f3] px-3.5 text-sm font-semibold text-[#1b1a18]"
          >
            {duration}
          </div>
        </div>
      </div>

      <div>
        <BentoInputLabel htmlFor="req-priority">Priority</BentoInputLabel>
        <div className="flex gap-2">
          {(["normal", "urgent"] as const).map((p) => (
            <button
              key={p}
              type="button"
              onClick={() => setPriority(p)}
              className={`bento-pill px-4 py-2 text-xs font-semibold capitalize border ${
                priority === p
                  ? p === "urgent"
                    ? "bg-[#ffd9d6] border-[#c43b31]/30 text-[#8f2d27]"
                    : "bg-[#1b1a18] border-[#1b1a18] text-white"
                  : "bg-white border-[#d6d3cc] text-[#5c5952] hover:bg-[#f7f6f3]"
              }`}
            >
              {p}
            </button>
          ))}
        </div>
      </div>

      <div>
        <BentoInputLabel htmlFor="req-reason" required>
          Reason / Notes
        </BentoInputLabel>
        <textarea
          id="req-reason"
          rows={3}
          value={reason}
          onChange={(e) => setReason(e.target.value)}
          placeholder="Share context for your manager or HR admin..."
          className={BENTO_INPUT_CLASS}
        />
      </div>

      {error && (
        <p className="rounded-[14px] bg-[#ffd9d6] px-3.5 py-2 text-xs font-medium text-[#8f2d27]">
          {error}
        </p>
      )}

      <div className="flex items-center justify-end gap-2 pt-2">
        <button
          type="button"
          onClick={onClose}
          className="bento-pill min-h-[44px] border border-[#d6d3cc] bg-white px-5 text-sm font-medium text-[#1b1a18] hover:bg-[#f7f6f3]"
        >
          Cancel
        </button>
        <button
          type="submit"
          className="bento-pill min-h-[44px] bg-[#ff7a29] px-6 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
        >
          Submit request
        </button>
      </div>
    </form>
  );
}

export function RequestModal({
  open,
  onClose,
  defaultType = "Annual Leave",
}: {
  open: boolean;
  onClose: () => void;
  defaultType?: RequestType;
}) {
  return (
    <BentoModal
      open={open}
      onClose={onClose}
      title={
        defaultType === "Punch Exemption"
          ? "Request punch correction"
          : "Submit new request"
      }
      subtitle="Appears immediately in the Leave & Exemptions approval pipeline."
    >
      {open && (
        <RequestModalForm
          key={defaultType}
          onClose={onClose}
          defaultType={defaultType}
        />
      )}
    </BentoModal>
  );
}

