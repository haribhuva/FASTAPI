export type Department =
  | "Engineering"
  | "Product"
  | "Design"
  | "Operations"
  | "People"
  | "Sales";

export type EmployeeStatus = "Active" | "On Leave" | "Onboarding" | "Inactive";

export type AttendanceStatus =
  | "present"
  | "absent"
  | "half-day"
  | "late"
  | "half-late"
  | "leave"
  | "wfh"
  | "holiday";

export type RequestType =
  | "Annual Leave"
  | "Sick Leave"
  | "Punch Exemption"
  | "WFH Request"
  | "Half Day";

export type RequestStage = "pending" | "review" | "approved" | "declined";

export type WorkLevel = "Unassigned" | "L1" | "L2" | "L3" | "L4" | "L5";

export type AvatarTone = "orange" | "blush" | "amber" | "mint" | "sky" | "ink";

export interface Employee {
  id: string;
  code: string;
  name: string;
  email: string;
  phone: string;
  role: string;
  department: Department;
  location: string;
  manager: string;
  employmentType: "Full-time" | "Part-time" | "Contract";
  status: EmployeeStatus;
  joinDate: string;
  workLevel: WorkLevel;
  shift: string;
  avatarTone: AvatarTone;
  punchState: "in" | "out" | "idle";
  lastPunchIn?: string;
  lastPunchOut?: string;
  attendanceRate: number;
  lateCount: number;
  earlyCount: number;
  leaveBalance: {
    annual: number;
    sick: number;
    casual: number;
  };
  leaveTotal: {
    annual: number;
    sick: number;
    casual: number;
  };
}

export interface AttendanceRecord {
  date: string; // YYYY-MM-DD
  employeeId: string;
  status: AttendanceStatus;
  punchIn?: string;
  punchOut?: string;
  note?: string;
}

export interface WaydtEntry {
  id: string;
  date: string; // YYYY-MM-DD
  employeeId: string;
  time: string;
  project: string;
  text: string;
}

export interface WorkplaceRequest {
  id: string;
  employeeId: string;
  employeeName: string;
  department: Department;
  type: RequestType;
  stage: RequestStage;
  startDate: string;
  endDate: string;
  duration: string;
  reason: string;
  submittedAt: string;
  priority: "normal" | "urgent";
}

export interface Holiday {
  id: string;
  name: string;
  date: string; // YYYY-MM-DD
  type: "National" | "Company" | "Optional";
}

export interface ShiftPreset {
  id: string;
  name: string;
  startTime: string;
  endTime: string;
  graceMinutes: number;
}

export interface WorkLevelPolicy {
  level: Exclude<WorkLevel, "Unassigned">;
  label: string;
  annual: number;
  sick: number;
  casual: number;
  monthlyLateLimit: number;
}

export interface WorkspaceState {
  currentUserId: string;
  currentMonth: { year: number; month: number }; // month: 0-11
  employees: Employee[];
  attendance: AttendanceRecord[];
  waydt: WaydtEntry[];
  requests: WorkplaceRequest[];
  holidays: Holiday[];
  shifts: ShiftPreset[];
  policies: WorkLevelPolicy[];
}
