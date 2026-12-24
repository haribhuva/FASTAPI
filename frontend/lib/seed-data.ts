import type {
  AttendanceRecord,
  AttendanceStatus,
  Employee,
  Holiday,
  ShiftPreset,
  WaydtEntry,
  WorkLevelPolicy,
  WorkplaceRequest,
  WorkspaceState,
} from "./types";

export const TODAY_ISO = "2026-12-22";

export const INITIAL_EMPLOYEES: Employee[] = [
  {
    id: "emp-gaurav",
    code: "EMP-1001",
    name: "Gaurav Sharma",
    email: "gaurav.sharma@workgrid.io",
    phone: "+91 98201 44120",
    role: "Lead Full-Stack Engineer",
    department: "Engineering",
    location: "Bengaluru, IN",
    manager: "Meera Nair",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2024-03-11",
    workLevel: "Unassigned",
    shift: "General (09:30 – 18:30)",
    avatarTone: "orange",
    punchState: "idle",
    attendanceRate: 84,
    lateCount: 2,
    earlyCount: 2,
    leaveBalance: { annual: 0, sick: 0, casual: 0 },
    leaveTotal: { annual: 0, sick: 0, casual: 0 },
  },
  {
    id: "emp-meera",
    code: "EMP-1002",
    name: "Meera Nair",
    email: "meera.nair@workgrid.io",
    phone: "+91 98450 22981",
    role: "VP of Engineering",
    department: "Engineering",
    location: "Bengaluru, IN",
    manager: "Arjun Rao",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2022-01-17",
    workLevel: "L5",
    shift: "Flex (10:00 – 19:00)",
    avatarTone: "ink",
    punchState: "in",
    lastPunchIn: "09:18",
    attendanceRate: 97,
    lateCount: 0,
    earlyCount: 1,
    leaveBalance: { annual: 14, sick: 7, casual: 4 },
    leaveTotal: { annual: 22, sick: 10, casual: 6 },
  },
  {
    id: "emp-ananya",
    code: "EMP-1003",
    name: "Ananya Iyer",
    email: "ananya.iyer@workgrid.io",
    phone: "+91 99012 73819",
    role: "Principal Product Designer",
    department: "Design",
    location: "Mumbai, IN",
    manager: "Kabir Verma",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2023-05-02",
    workLevel: "L4",
    shift: "General (09:30 – 18:30)",
    avatarTone: "blush",
    punchState: "in",
    lastPunchIn: "09:26",
    attendanceRate: 95,
    lateCount: 1,
    earlyCount: 0,
    leaveBalance: { annual: 11, sick: 8, casual: 3 },
    leaveTotal: { annual: 18, sick: 10, casual: 6 },
  },
  {
    id: "emp-rohan",
    code: "EMP-1004",
    name: "Rohan Deshmukh",
    email: "rohan.d@workgrid.io",
    phone: "+91 97641 11203",
    role: "Senior Product Manager",
    department: "Product",
    location: "Pune, IN",
    manager: "Kabir Verma",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2023-08-21",
    workLevel: "L4",
    shift: "Flex (10:00 – 19:00)",
    avatarTone: "amber",
    punchState: "in",
    lastPunchIn: "10:14",
    attendanceRate: 91,
    lateCount: 2,
    earlyCount: 0,
    leaveBalance: { annual: 9, sick: 6, casual: 5 },
    leaveTotal: { annual: 18, sick: 10, casual: 6 },
  },
  {
    id: "emp-priya",
    code: "EMP-1005",
    name: "Priya Menon",
    email: "priya.menon@workgrid.io",
    phone: "+91 98114 55392",
    role: "People Operations Lead",
    department: "People",
    location: "Delhi, IN",
    manager: "Arjun Rao",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2022-09-05",
    workLevel: "L3",
    shift: "General (09:30 – 18:30)",
    avatarTone: "mint",
    punchState: "in",
    lastPunchIn: "09:12",
    attendanceRate: 99,
    lateCount: 0,
    earlyCount: 0,
    leaveBalance: { annual: 12, sick: 9, casual: 4 },
    leaveTotal: { annual: 16, sick: 8, casual: 6 },
  },
  {
    id: "emp-kabir",
    code: "EMP-1006",
    name: "Kabir Verma",
    email: "kabir.verma@workgrid.io",
    phone: "+91 98330 89012",
    role: "Head of Product & Design",
    department: "Product",
    location: "Mumbai, IN",
    manager: "Arjun Rao",
    employmentType: "Full-time",
    status: "On Leave",
    joinDate: "2021-11-08",
    workLevel: "L5",
    shift: "Flex (10:00 – 19:00)",
    avatarTone: "sky",
    punchState: "out",
    lastPunchIn: "09:42",
    lastPunchOut: "18:10",
    attendanceRate: 93,
    lateCount: 1,
    earlyCount: 1,
    leaveBalance: { annual: 8, sick: 9, casual: 2 },
    leaveTotal: { annual: 22, sick: 10, casual: 6 },
  },
  {
    id: "emp-tanya",
    code: "EMP-1007",
    name: "Tanya Kapoor",
    email: "tanya.kapoor@workgrid.io",
    phone: "+91 98712 40928",
    role: "Account Executive",
    department: "Sales",
    location: "Gurugram, IN",
    manager: "Siddharth Bose",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2024-06-10",
    workLevel: "L2",
    shift: "Early (08:30 – 17:30)",
    avatarTone: "amber",
    punchState: "in",
    lastPunchIn: "08:27",
    attendanceRate: 96,
    lateCount: 0,
    earlyCount: 1,
    leaveBalance: { annual: 10, sick: 5, casual: 3 },
    leaveTotal: { annual: 14, sick: 8, casual: 4 },
  },
  {
    id: "emp-dev",
    code: "EMP-1008",
    name: "Dev Patel",
    email: "dev.patel@workgrid.io",
    phone: "+91 98251 77621",
    role: "Platform Engineer",
    department: "Engineering",
    location: "Ahmedabad, IN",
    manager: "Meera Nair",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2024-10-01",
    workLevel: "L3",
    shift: "General (09:30 – 18:30)",
    avatarTone: "mint",
    punchState: "in",
    lastPunchIn: "09:49",
    attendanceRate: 89,
    lateCount: 3,
    earlyCount: 0,
    leaveBalance: { annual: 13, sick: 7, casual: 5 },
    leaveTotal: { annual: 16, sick: 8, casual: 6 },
  },
  {
    id: "emp-nisha",
    code: "EMP-1009",
    name: "Nisha Kulkarni",
    email: "nisha.k@workgrid.io",
    phone: "+91 99201 38411",
    role: "Operations Analyst",
    department: "Operations",
    location: "Pune, IN",
    manager: "Arjun Rao",
    employmentType: "Full-time",
    status: "Onboarding",
    joinDate: "2026-12-08",
    workLevel: "L1",
    shift: "General (09:30 – 18:30)",
    avatarTone: "sky",
    punchState: "in",
    lastPunchIn: "09:24",
    attendanceRate: 100,
    lateCount: 0,
    earlyCount: 0,
    leaveBalance: { annual: 12, sick: 6, casual: 4 },
    leaveTotal: { annual: 12, sick: 6, casual: 4 },
  },
  {
    id: "emp-siddharth",
    code: "EMP-1010",
    name: "Siddharth Bose",
    email: "sid.bose@workgrid.io",
    phone: "+91 98301 51190",
    role: "Sales Director",
    department: "Sales",
    location: "Kolkata, IN",
    manager: "Arjun Rao",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2022-04-14",
    workLevel: "L4",
    shift: "Early (08:30 – 17:30)",
    avatarTone: "blush",
    punchState: "out",
    lastPunchIn: "08:35",
    lastPunchOut: "17:42",
    attendanceRate: 92,
    lateCount: 1,
    earlyCount: 2,
    leaveBalance: { annual: 6, sick: 8, casual: 1 },
    leaveTotal: { annual: 18, sick: 10, casual: 6 },
  },
  {
    id: "emp-isha",
    code: "EMP-1011",
    name: "Isha Joshi",
    email: "isha.joshi@workgrid.io",
    phone: "+91 98290 66234",
    role: "UX Researcher",
    department: "Design",
    location: "Jaipur, IN",
    manager: "Ananya Iyer",
    employmentType: "Part-time",
    status: "Active",
    joinDate: "2025-02-18",
    workLevel: "L2",
    shift: "Flex (10:00 – 19:00)",
    avatarTone: "orange",
    punchState: "idle",
    attendanceRate: 90,
    lateCount: 1,
    earlyCount: 1,
    leaveBalance: { annual: 8, sick: 6, casual: 2 },
    leaveTotal: { annual: 14, sick: 8, casual: 4 },
  },
  {
    id: "emp-arjun",
    code: "EMP-1012",
    name: "Arjun Rao",
    email: "arjun.rao@workgrid.io",
    phone: "+91 98451 10022",
    role: "Chief Operating Officer",
    department: "Operations",
    location: "Bengaluru, IN",
    manager: "Board",
    employmentType: "Full-time",
    status: "Active",
    joinDate: "2021-01-04",
    workLevel: "L5",
    shift: "Flex (10:00 – 19:00)",
    avatarTone: "ink",
    punchState: "in",
    lastPunchIn: "09:05",
    attendanceRate: 98,
    lateCount: 0,
    earlyCount: 0,
    leaveBalance: { annual: 17, sick: 10, casual: 5 },
    leaveTotal: { annual: 22, sick: 10, casual: 6 },
  },
];

export const INITIAL_HOLIDAYS: Holiday[] = [
  { id: "hol-1", name: "Christmas Day", date: "2026-12-25", type: "National" },
  { id: "hol-2", name: "Year-End Recharge", date: "2026-12-31", type: "Company" },
  { id: "hol-3", name: "New Year's Day", date: "2027-01-01", type: "National" },
  { id: "hol-4", name: "Makar Sankranti", date: "2027-01-14", type: "Optional" },
  { id: "hol-5", name: "Republic Day", date: "2027-01-26", type: "National" },
];

export const INITIAL_SHIFTS: ShiftPreset[] = [
  { id: "sh-1", name: "Early (08:30 – 17:30)", startTime: "08:30", endTime: "17:30", graceMinutes: 15 },
  { id: "sh-2", name: "General (09:30 – 18:30)", startTime: "09:30", endTime: "18:30", graceMinutes: 15 },
  { id: "sh-3", name: "Flex (10:00 – 19:00)", startTime: "10:00", endTime: "19:00", graceMinutes: 20 },
  { id: "sh-4", name: "Night (20:00 – 05:00)", startTime: "20:00", endTime: "05:00", graceMinutes: 10 },
];

export const INITIAL_POLICIES: WorkLevelPolicy[] = [
  { level: "L1", label: "Associate", annual: 12, sick: 6, casual: 4, monthlyLateLimit: 2 },
  { level: "L2", label: "Specialist", annual: 14, sick: 8, casual: 4, monthlyLateLimit: 2 },
  { level: "L3", label: "Senior", annual: 16, sick: 8, casual: 6, monthlyLateLimit: 2 },
  { level: "L4", label: "Lead / Director", annual: 18, sick: 10, casual: 6, monthlyLateLimit: 3 },
  { level: "L5", label: "Executive", annual: 22, sick: 10, casual: 6, monthlyLateLimit: 3 },
];

function buildInitialAttendance(): AttendanceRecord[] {
  const records: AttendanceRecord[] = [];
  // Faithfully mirror A · Bento grid-html/Main.dc.html for Gaurav in December 2026
  const gauravAbsent = new Set([1, 2, 3, 4, 5, 7, 8, 9, 10, 14, 15, 16]);
  for (let day = 1; day <= 22; day++) {
    const dt = new Date(2026, 11, day);
    const dow = dt.getDay();
    if (dow === 0 || dow === 6) continue;
    const dateKey = `2026-12-${String(day).padStart(2, "0")}`;
    if (gauravAbsent.has(day)) {
      records.push({
        date: dateKey,
        employeeId: "emp-gaurav",
        status: "absent",
        note: "No punch recorded",
      });
    } else if (day === 11) {
      records.push({
        date: dateKey,
        employeeId: "emp-gaurav",
        status: "half-late",
        punchIn: "11:02",
        punchOut: "15:15",
        note: "Late arrival + early departure",
      });
    } else if (day === 17) {
      records.push({
        date: dateKey,
        employeeId: "emp-gaurav",
        status: "half-day",
        punchIn: "09:42",
        punchOut: "14:00",
        note: "Half day shift",
      });
    } else if (day === 18) {
      records.push({
        date: dateKey,
        employeeId: "emp-gaurav",
        status: "late",
        punchIn: "10:18",
        punchOut: "18:45",
        note: "Traffic delay",
      });
    } else if (day === 21) {
      records.push({
        date: dateKey,
        employeeId: "emp-gaurav",
        status: "wfh",
        punchIn: "09:30",
        punchOut: "18:22",
        note: "Sprint planning remote",
      });
    } else if (day === 22) {
      records.push({
        date: dateKey,
        employeeId: "emp-gaurav",
        status: "half-day",
        note: "Not punched in yet",
      });
    }
  }

  // Deterministic attendance pattern for the rest of the team in December 2026
  const others = INITIAL_EMPLOYEES.filter((e) => e.id !== "emp-gaurav");
  others.forEach((emp, idx) => {
    for (let day = 1; day <= 22; day++) {
      const dt = new Date(2026, 11, day);
      const dow = dt.getDay();
      if (dow === 0 || dow === 6) continue;
      const dateKey = `2026-12-${String(day).padStart(2, "0")}`;
      const seed = (idx * 7 + day * 13) % 29;
      let status: AttendanceStatus = "present";
      let punchIn = "09:22";
      let punchOut = "18:30";
      let note = "On time";

      if (emp.id === "emp-kabir" && day >= 21) {
        status = "leave";
        punchIn = "";
        punchOut = "";
        note = "Approved annual leave";
      } else if (day === 22 && emp.id === "emp-isha") {
        status = "absent";
        punchIn = "";
        punchOut = "";
        note = "Pending punch";
      } else if (seed === 0) {
        status = "absent";
        punchIn = "";
        punchOut = "";
        note = "Unplanned absence";
      } else if (seed === 3 || seed === 17) {
        status = "late";
        punchIn = "10:12";
        punchOut = "19:02";
        note = "Arrived past grace period";
      } else if (seed === 8) {
        status = "wfh";
        punchIn = "09:28";
        punchOut = "18:35";
        note = "Approved remote day";
      } else if (seed === 12) {
        status = "half-day";
        punchIn = "09:30";
        punchOut = "14:00";
        note = "Personal errand";
      } else if (seed === 19) {
        status = "leave";
        punchIn = "";
        punchOut = "";
        note = "Planned leave";
      } else {
        const min = 5 + ((idx * 5 + day * 3) % 26);
        punchIn = `09:${String(min).padStart(2, "0")}`;
        punchOut = day === 22 && emp.punchState === "in" ? "" : `18:${String(18 + (min % 32)).padStart(2, "0")}`;
      }

      records.push({
        date: dateKey,
        employeeId: emp.id,
        status,
        punchIn: punchIn || undefined,
        punchOut: punchOut || undefined,
        note,
      });
    }
  });

  // Mark Christmas holiday across company
  INITIAL_EMPLOYEES.forEach((emp) => {
    records.push({
      date: "2026-12-25",
      employeeId: emp.id,
      status: "holiday",
      note: "Christmas Day",
    });
    records.push({
      date: "2026-12-31",
      employeeId: emp.id,
      status: "holiday",
      note: "Year-End Recharge",
    });
  });

  return records;
}

export const INITIAL_WAYDT: WaydtEntry[] = [
  {
    id: "w-1",
    date: "2026-12-21",
    employeeId: "emp-gaurav",
    time: "10:15",
    project: "Frontend v2",
    text: "Mapped out Bento tokens, typography scale, and responsive shell grid.",
  },
  {
    id: "w-2",
    date: "2026-12-21",
    employeeId: "emp-gaurav",
    time: "15:40",
    project: "Auth API",
    text: "Verified FastAPI login proxy and error handling states.",
  },
  {
    id: "w-3",
    date: "2026-12-22",
    employeeId: "emp-meera",
    time: "10:05",
    project: "Architecture",
    text: "Reviewed Q1 hiring plan and platform reliability SLOs.",
  },
  {
    id: "w-4",
    date: "2026-12-22",
    employeeId: "emp-ananya",
    time: "11:20",
    project: "Design System",
    text: "Finalized pill button contrast and mobile dock spacing specs.",
  },
];

export const INITIAL_REQUESTS: WorkplaceRequest[] = [
  {
    id: "req-1",
    employeeId: "emp-gaurav",
    employeeName: "Gaurav Sharma",
    department: "Engineering",
    type: "Punch Exemption",
    stage: "pending",
    startDate: "2026-12-11",
    endDate: "2026-12-11",
    duration: "1 punch",
    reason: "Biometric reader was offline during morning check-in at Building B.",
    submittedAt: "2 hours ago",
    priority: "urgent",
  },
  {
    id: "req-2",
    employeeId: "emp-dev",
    employeeName: "Dev Patel",
    department: "Engineering",
    type: "Annual Leave",
    stage: "pending",
    startDate: "2026-12-28",
    endDate: "2026-12-30",
    duration: "3 days",
    reason: "Year-end family trip to Udaipur.",
    submittedAt: "5 hours ago",
    priority: "normal",
  },
  {
    id: "req-3",
    employeeId: "emp-tanya",
    employeeName: "Tanya Kapoor",
    department: "Sales",
    type: "WFH Request",
    stage: "pending",
    startDate: "2026-12-24",
    endDate: "2026-12-24",
    duration: "1 day",
    reason: "Wrapping Q4 renewal calls remotely before holiday travel.",
    submittedAt: "Yesterday",
    priority: "normal",
  },
  {
    id: "req-4",
    employeeId: "emp-rohan",
    employeeName: "Rohan Deshmukh",
    department: "Product",
    type: "Sick Leave",
    stage: "review",
    startDate: "2026-12-23",
    endDate: "2026-12-23",
    duration: "1 day",
    reason: "Scheduled dental follow-up in the morning; back online Thursday.",
    submittedAt: "Yesterday",
    priority: "normal",
  },
  {
    id: "req-5",
    employeeId: "emp-isha",
    employeeName: "Isha Joshi",
    department: "Design",
    type: "Half Day",
    stage: "review",
    startDate: "2026-12-22",
    endDate: "2026-12-22",
    duration: "0.5 day",
    reason: "Attending university guest lecture on research synthesis.",
    submittedAt: "2 days ago",
    priority: "normal",
  },
  {
    id: "req-6",
    employeeId: "emp-kabir",
    employeeName: "Kabir Verma",
    department: "Product",
    type: "Annual Leave",
    stage: "approved",
    startDate: "2026-12-21",
    endDate: "2026-12-24",
    duration: "4 days",
    reason: "Winter vacation; Rohan covering product standups.",
    submittedAt: "1 week ago",
    priority: "normal",
  },
  {
    id: "req-7",
    employeeId: "emp-ananya",
    employeeName: "Ananya Iyer",
    department: "Design",
    type: "WFH Request",
    stage: "approved",
    startDate: "2026-12-18",
    endDate: "2026-12-18",
    duration: "1 day",
    reason: "Focus day for Q1 design tokens audit.",
    submittedAt: "5 days ago",
    priority: "normal",
  },
  {
    id: "req-8",
    employeeId: "emp-siddharth",
    employeeName: "Siddharth Bose",
    department: "Sales",
    type: "Annual Leave",
    stage: "declined",
    startDate: "2026-12-29",
    endDate: "2026-12-30",
    duration: "2 days",
    reason: "Overlaps with final Q4 enterprise closing week.",
    submittedAt: "4 days ago",
    priority: "urgent",
  },
];

export const INITIAL_STATE: WorkspaceState = {
  currentUserId: "emp-gaurav",
  currentMonth: { year: 2026, month: 11 }, // December 2026
  employees: INITIAL_EMPLOYEES,
  attendance: buildInitialAttendance(),
  waydt: INITIAL_WAYDT,
  requests: INITIAL_REQUESTS,
  holidays: INITIAL_HOLIDAYS,
  shifts: INITIAL_SHIFTS,
  policies: INITIAL_POLICIES,
};

export const AVATAR_TONE_CLASSES: Record<string, string> = {
  orange: "bg-[#ff7a29] text-[#1b1a18]",
  blush: "bg-[#ffd9d6] text-[#8f2d27]",
  amber: "bg-[#ffe7b3] text-[#8a5a00]",
  mint: "bg-[#d8f0dc] text-[#1f6a33]",
  sky: "bg-[#dce8f7] text-[#1e4d82]",
  ink: "bg-[#1b1a18] text-white",
};

export const STATUS_META: Record<
  AttendanceStatus,
  { label: string; shortLabel: string; bg: string; text: string; dot: string }
> = {
  present: { label: "Present", shortLabel: "Present", bg: "bg-[#d8f0dc]", text: "text-[#1f6a33]", dot: "bg-[#1f6a33]" },
  wfh: { label: "Remote (WFH)", shortLabel: "WFH", bg: "bg-[#dce8f7]", text: "text-[#1e4d82]", dot: "bg-[#1e4d82]" },
  absent: { label: "Absent", shortLabel: "Absent", bg: "bg-[#ffd9d6]", text: "text-[#8f2d27]", dot: "bg-[#c43b31]" },
  late: { label: "Late", shortLabel: "Late", bg: "bg-[#ffe7b3]", text: "text-[#8a5a00]", dot: "bg-[#c48200]" },
  "half-late": { label: "Half day · Late", shortLabel: "½ · Late", bg: "bg-[#ffe7b3]", text: "text-[#8a5a00]", dot: "bg-[#c48200]" },
  "half-day": { label: "Half day", shortLabel: "½ day", bg: "bg-white", text: "text-[#1b1a18]", dot: "bg-[#1b1a18]" },
  leave: { label: "On Leave", shortLabel: "Leave", bg: "bg-[#ebe7de]", text: "text-[#5c5952]", dot: "bg-[#5c5952]" },
  holiday: { label: "Holiday", shortLabel: "Holiday", bg: "bg-[#fff1e6]", text: "text-[#9a3c00]", dot: "bg-[#ff7a29]" },
};
