"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  useSyncExternalStore,
  type ReactNode,
} from "react";
import { INITIAL_STATE, TODAY_ISO } from "./seed-data";
import type {
  AttendanceStatus,
  Employee,
  Holiday,
  RequestStage,
  ShiftPreset,
  WaydtEntry,
  WorkLevel,
  WorkLevelPolicy,
  WorkplaceRequest,
  WorkspaceState,
} from "./types";

const STORAGE_KEY = "workgrid-bento-state-v1";

let memoryState: WorkspaceState = INITIAL_STATE;
let hasReadStorage = false;
const listeners = new Set<() => void>();

function emitChange() {
  listeners.forEach((listener) => listener());
}

function readFromStorage(): WorkspaceState {
  if (typeof window === "undefined") return INITIAL_STATE;
  if (!hasReadStorage) {
    hasReadStorage = true;
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw) as WorkspaceState;
        if (parsed && Array.isArray(parsed.employees) && parsed.employees.length > 0) {
          memoryState = parsed;
        }
      }
    } catch {
      // Fall back to seed state
    }
  }
  return memoryState;
}

function writeStore(updater: (prev: WorkspaceState) => WorkspaceState) {
  memoryState = updater(readFromStorage());
  if (typeof window !== "undefined") {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(memoryState));
    } catch {
      // Storage full or unavailable
    }
  }
  emitChange();
}

function subscribeStore(listener: () => void) {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

function getClientSnapshot(): WorkspaceState {
  return readFromStorage();
}

function getServerSnapshot(): WorkspaceState {
  return INITIAL_STATE;
}

const emptySubscribe = () => () => {};

interface WorkspaceContextValue {
  state: WorkspaceState;
  currentUser: Employee;
  hydrated: boolean;
  toast: string | null;
  notify: (msg: string) => void;
  setCurrentUser: (employeeId: string) => void;
  togglePunch: (employeeId?: string) => void;
  addEmployee: (emp: Omit<Employee, "id" | "punchState" | "attendanceRate" | "lateCount" | "earlyCount">) => Employee;
  updateEmployee: (id: string, patch: Partial<Employee>) => void;
  deleteEmployee: (id: string) => void;
  assignWorkLevel: (employeeId: string, level: WorkLevel) => void;
  setAttendanceStatus: (employeeId: string, date: string, status: AttendanceStatus, note?: string) => void;
  addWaydtEntry: (entry: Omit<WaydtEntry, "id">) => void;
  deleteWaydtEntry: (id: string) => void;
  addRequest: (req: Omit<WorkplaceRequest, "id" | "submittedAt" | "stage">) => void;
  moveRequestStage: (requestId: string, stage: RequestStage) => void;
  deleteRequest: (requestId: string) => void;
  addHoliday: (holiday: Omit<Holiday, "id">) => void;
  deleteHoliday: (id: string) => void;
  addShift: (shift: Omit<ShiftPreset, "id">) => void;
  deleteShift: (id: string) => void;
  updatePolicy: (level: WorkLevelPolicy["level"], patch: Partial<WorkLevelPolicy>) => void;
  resetDemoData: () => void;
}

const WorkspaceContext = createContext<WorkspaceContextValue | null>(null);

export function WorkspaceProvider({ children }: { children: ReactNode }) {
  const state = useSyncExternalStore(
    subscribeStore,
    getClientSnapshot,
    getServerSnapshot
  );
  const hydrated = useSyncExternalStore(
    emptySubscribe,
    () => true,
    () => false
  );
  const [toast, setToast] = useState<string | null>(null);

  const notify = useCallback((msg: string) => {
    setToast(msg);
  }, []);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 3200);
    return () => window.clearTimeout(timer);
  }, [toast]);

  const currentUser = useMemo(() => {
    return (
      state.employees.find((e) => e.id === state.currentUserId) ?? state.employees[0]
    );
  }, [state.employees, state.currentUserId]);

  const setCurrentUser = useCallback((employeeId: string) => {
    writeStore((prev) => ({ ...prev, currentUserId: employeeId }));
  }, []);

  const togglePunch = useCallback(
    (employeeId?: string) => {
      const now = new Date();
      const timeStr = `${String(now.getHours()).padStart(2, "0")}:${String(
        now.getMinutes()
      ).padStart(2, "0")}`;

      writeStore((prev) => {
        const targetId = employeeId ?? prev.currentUserId;
        const emp = prev.employees.find((e) => e.id === targetId);
        if (!emp) return prev;

        const nextPunchIn = emp.punchState !== "in";
        const updatedEmployees = prev.employees.map((item) => {
          if (item.id !== targetId) return item;
          if (nextPunchIn) {
            return {
              ...item,
              punchState: "in" as const,
              lastPunchIn: timeStr,
              lastPunchOut: undefined,
            };
          }
          return {
            ...item,
            punchState: "out" as const,
            lastPunchOut: timeStr,
          };
        });

        const existingIdx = prev.attendance.findIndex(
          (r) => r.employeeId === targetId && r.date === TODAY_ISO
        );
        const nextAttendance = [...prev.attendance];
        const nextRecord = {
          date: TODAY_ISO,
          employeeId: targetId,
          status: "present" as AttendanceStatus,
          punchIn: nextPunchIn ? timeStr : emp.lastPunchIn ?? timeStr,
          punchOut: nextPunchIn ? undefined : timeStr,
          note: nextPunchIn ? "Punched in live" : "Shift completed",
        };
        if (existingIdx >= 0) {
          nextAttendance[existingIdx] = nextRecord;
        } else {
          nextAttendance.push(nextRecord);
        }

        return {
          ...prev,
          employees: updatedEmployees,
          attendance: nextAttendance,
        };
      });

      notify(`Attendance updated at ${timeStr}`);
    },
    [notify]
  );

  const addEmployee = useCallback(
    (
      emp: Omit<
        Employee,
        "id" | "punchState" | "attendanceRate" | "lateCount" | "earlyCount"
      >
    ) => {
      const created: Employee = {
        ...emp,
        id: `emp-${Date.now()}`,
        punchState: "idle",
        attendanceRate: 100,
        lateCount: 0,
        earlyCount: 0,
      };
      writeStore((prev) => ({
        ...prev,
        employees: [created, ...prev.employees],
      }));
      notify(`${created.name} added to the directory`);
      return created;
    },
    [notify]
  );

  const updateEmployee = useCallback(
    (id: string, patch: Partial<Employee>) => {
      writeStore((prev) => ({
        ...prev,
        employees: prev.employees.map((e) => (e.id === id ? { ...e, ...patch } : e)),
      }));
      notify("Employee profile updated");
    },
    [notify]
  );

  const deleteEmployee = useCallback(
    (id: string) => {
      writeStore((prev) => {
        if (prev.employees.length <= 1) return prev;
        const remaining = prev.employees.filter((e) => e.id !== id);
        return {
          ...prev,
          currentUserId: prev.currentUserId === id ? remaining[0].id : prev.currentUserId,
          employees: remaining,
          attendance: prev.attendance.filter((r) => r.employeeId !== id),
          waydt: prev.waydt.filter((w) => w.employeeId !== id),
        };
      });
      notify("Employee removed");
    },
    [notify]
  );

  const assignWorkLevel = useCallback(
    (employeeId: string, level: WorkLevel) => {
      writeStore((prev) => {
        const policy = prev.policies.find((p) => p.level === level);
        return {
          ...prev,
          employees: prev.employees.map((e) => {
            if (e.id !== employeeId) return e;
            if (!policy) {
              return {
                ...e,
                workLevel: "Unassigned",
                leaveBalance: { annual: 0, sick: 0, casual: 0 },
                leaveTotal: { annual: 0, sick: 0, casual: 0 },
              };
            }
            return {
              ...e,
              workLevel: level,
              leaveBalance: {
                annual: policy.annual,
                sick: policy.sick,
                casual: policy.casual,
              },
              leaveTotal: {
                annual: policy.annual,
                sick: policy.sick,
                casual: policy.casual,
              },
            };
          }),
        };
      });
      notify(level === "Unassigned" ? "Work level cleared" : `Assigned work level ${level}`);
    },
    [notify]
  );

  const setAttendanceStatus = useCallback(
    (employeeId: string, date: string, status: AttendanceStatus, note?: string) => {
      writeStore((prev) => {
        const idx = prev.attendance.findIndex(
          (r) => r.employeeId === employeeId && r.date === date
        );
        const next = [...prev.attendance];
        const record = {
          date,
          employeeId,
          status,
          note: note ?? (idx >= 0 ? next[idx].note : undefined),
          punchIn: idx >= 0 ? next[idx].punchIn : status === "present" ? "09:25" : undefined,
          punchOut: idx >= 0 ? next[idx].punchOut : status === "present" ? "18:30" : undefined,
        };
        if (idx >= 0) next[idx] = record;
        else next.push(record);
        return { ...prev, attendance: next };
      });
      notify(`Marked ${date} as ${status}`);
    },
    [notify]
  );

  const addWaydtEntry = useCallback(
    (entry: Omit<WaydtEntry, "id">) => {
      const created: WaydtEntry = {
        ...entry,
        id: `w-${Date.now()}`,
      };
      writeStore((prev) => ({
        ...prev,
        waydt: [created, ...prev.waydt],
      }));
      notify("WAYDT entry logged");
    },
    [notify]
  );

  const deleteWaydtEntry = useCallback((id: string) => {
    writeStore((prev) => ({
      ...prev,
      waydt: prev.waydt.filter((w) => w.id !== id),
    }));
  }, []);

  const addRequest = useCallback(
    (req: Omit<WorkplaceRequest, "id" | "submittedAt" | "stage">) => {
      const created: WorkplaceRequest = {
        ...req,
        id: `req-${Date.now()}`,
        stage: "pending",
        submittedAt: "Just now",
      };
      writeStore((prev) => ({
        ...prev,
        requests: [created, ...prev.requests],
      }));
      notify(`${req.type} submitted`);
    },
    [notify]
  );

  const moveRequestStage = useCallback(
    (requestId: string, stage: RequestStage) => {
      writeStore((prev) => ({
        ...prev,
        requests: prev.requests.map((r) =>
          r.id === requestId ? { ...r, stage } : r
        ),
      }));
      notify(`Request moved to ${stage}`);
    },
    [notify]
  );

  const deleteRequest = useCallback(
    (requestId: string) => {
      writeStore((prev) => ({
        ...prev,
        requests: prev.requests.filter((r) => r.id !== requestId),
      }));
      notify("Request deleted");
    },
    [notify]
  );

  const addHoliday = useCallback(
    (holiday: Omit<Holiday, "id">) => {
      const created: Holiday = { ...holiday, id: `hol-${Date.now()}` };
      writeStore((prev) => {
        const nextHolidays = [...prev.holidays, created].sort((a, b) =>
          a.date.localeCompare(b.date)
        );
        const holidayRecords = prev.employees.map((emp) => ({
          date: created.date,
          employeeId: emp.id,
          status: "holiday" as AttendanceStatus,
          note: created.name,
        }));
        return {
          ...prev,
          holidays: nextHolidays,
          attendance: [
            ...prev.attendance.filter((r) => r.date !== created.date),
            ...holidayRecords,
          ],
        };
      });
      notify(`Added holiday: ${holiday.name}`);
    },
    [notify]
  );

  const deleteHoliday = useCallback(
    (id: string) => {
      writeStore((prev) => {
        const target = prev.holidays.find((h) => h.id === id);
        return {
          ...prev,
          holidays: prev.holidays.filter((h) => h.id !== id),
          attendance: target
            ? prev.attendance.filter(
                (r) => !(r.date === target.date && r.status === "holiday")
              )
            : prev.attendance,
        };
      });
      notify("Holiday removed");
    },
    [notify]
  );

  const addShift = useCallback(
    (shift: Omit<ShiftPreset, "id">) => {
      writeStore((prev) => ({
        ...prev,
        shifts: [...prev.shifts, { ...shift, id: `sh-${Date.now()}` }],
      }));
      notify(`Added shift: ${shift.name}`);
    },
    [notify]
  );

  const deleteShift = useCallback(
    (id: string) => {
      writeStore((prev) => ({
        ...prev,
        shifts: prev.shifts.filter((s) => s.id !== id),
      }));
      notify("Shift removed");
    },
    [notify]
  );

  const updatePolicy = useCallback(
    (level: WorkLevelPolicy["level"], patch: Partial<WorkLevelPolicy>) => {
      writeStore((prev) => ({
        ...prev,
        policies: prev.policies.map((p) =>
          p.level === level ? { ...p, ...patch } : p
        ),
      }));
      notify(`Updated ${level} policy`);
    },
    [notify]
  );

  const resetDemoData = useCallback(() => {
    memoryState = INITIAL_STATE;
    hasReadStorage = true;
    try {
      window.localStorage.removeItem(STORAGE_KEY);
    } catch {
      // ignore
    }
    emitChange();
    notify("Workspace reset to demo data");
  }, [notify]);

  const value = useMemo<WorkspaceContextValue>(
    () => ({
      state,
      currentUser,
      hydrated,
      toast,
      notify,
      setCurrentUser,
      togglePunch,
      addEmployee,
      updateEmployee,
      deleteEmployee,
      assignWorkLevel,
      setAttendanceStatus,
      addWaydtEntry,
      deleteWaydtEntry,
      addRequest,
      moveRequestStage,
      deleteRequest,
      addHoliday,
      deleteHoliday,
      addShift,
      deleteShift,
      updatePolicy,
      resetDemoData,
    }),
    [
      state,
      currentUser,
      hydrated,
      toast,
      notify,
      setCurrentUser,
      togglePunch,
      addEmployee,
      updateEmployee,
      deleteEmployee,
      assignWorkLevel,
      setAttendanceStatus,
      addWaydtEntry,
      deleteWaydtEntry,
      addRequest,
      moveRequestStage,
      deleteRequest,
      addHoliday,
      deleteHoliday,
      addShift,
      deleteShift,
      updatePolicy,
      resetDemoData,
    ]
  );

  return (
    <WorkspaceContext.Provider value={value}>
      {children}
      {toast && (
        <div
          role="status"
          aria-live="polite"
          className="fixed bottom-24 left-1/2 z-[100] -translate-x-1/2 rounded-full bg-[#1b1a18] px-5 py-2.5 text-sm font-medium text-white shadow-xl lg:bottom-6 animate-bento-in flex items-center gap-2"
        >
          <span className="h-2 w-2 rounded-full bg-[#ff7a29]" />
          {toast}
        </div>
      )}
    </WorkspaceContext.Provider>
  );
}

export function useWorkspace() {
  const ctx = useContext(WorkspaceContext);
  if (!ctx) {
    throw new Error("useWorkspace must be used within a WorkspaceProvider");
  }
  return ctx;
}
