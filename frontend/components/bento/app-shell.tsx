"use client";

import { useEffect, useMemo, useState, type ReactNode } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Bell,
  CalendarDays,
  ChevronLeft,
  ChevronRight,
  KanbanSquare,
  LayoutDashboard,
  LogOut,
  Search,
  Settings,
  UserPlus,
  Users,
  Clock,
  ArrowUpRight,
  X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useWorkspace } from "@/lib/workspace-context";
import { AvatarBadge, StatusPill } from "./primitives";

interface NavItem {
  label: string;
  shortLabel: string;
  href: string;
  icon: typeof LayoutDashboard;
  badgeKey?: "pending";
}

const NAV_ITEMS: NavItem[] = [
  {
    label: "Admin Overview",
    shortLabel: "Admin",
    href: "/admin",
    icon: LayoutDashboard,
  },
  {
    label: "My Dashboard",
    shortLabel: "Today",
    href: "/homepage",
    icon: Clock,
  },
  {
    label: "Calendar",
    shortLabel: "Calendar",
    href: "/calendar",
    icon: CalendarDays,
  },
  {
    label: "Employees",
    shortLabel: "People",
    href: "/employees",
    icon: Users,
  },
  {
    label: "Add Employee",
    shortLabel: "Add",
    href: "/employees/new",
    icon: UserPlus,
  },
  {
    label: "Leave Pipeline",
    shortLabel: "Pipeline",
    href: "/requests",
    icon: KanbanSquare,
    badgeKey: "pending",
  },
  {
    label: "Settings",
    shortLabel: "Settings",
    href: "/settings",
    icon: Settings,
  },
];

const MOBILE_DOCK_ITEMS = NAV_ITEMS.filter((item) =>
  ["/admin", "/homepage", "/calendar", "/employees", "/requests"].includes(item.href)
);

export function AppShell({
  children,
  headerLeft,
  headerActions,
}: {
  children: ReactNode;
  headerLeft?: ReactNode;
  headerActions?: ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const { state, currentUser, setCurrentUser } = useWorkspace();
  const [collapsed, setCollapsed] = useState(false);
  const [commandOpen, setCommandOpen] = useState(false);
  const [commandQuery, setCommandQuery] = useState("");
  const [notifOpen, setNotifOpen] = useState(false);

  const pendingRequests = useMemo(
    () => state.requests.filter((r) => r.stage === "pending" || r.stage === "review"),
    [state.requests]
  );

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCommandOpen((prev) => !prev);
      }
      if (e.key === "Escape") {
        setCommandOpen(false);
        setNotifOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const isActive = (href: string) => {
    if (href === "/employees") {
      return pathname === "/employees";
    }
    return pathname === href || (href !== "/" && pathname.startsWith(`${href}/`));
  };

  const filteredNav = useMemo(() => {
    const q = commandQuery.trim().toLowerCase();
    if (!q) return NAV_ITEMS;
    return NAV_ITEMS.filter((item) => item.label.toLowerCase().includes(q));
  }, [commandQuery]);

  const filteredEmployees = useMemo(() => {
    const q = commandQuery.trim().toLowerCase();
    if (!q) return state.employees.slice(0, 5);
    return state.employees
      .filter(
        (e) =>
          e.name.toLowerCase().includes(q) ||
          e.department.toLowerCase().includes(q) ||
          e.role.toLowerCase().includes(q) ||
          e.code.toLowerCase().includes(q)
      )
      .slice(0, 6);
  }, [commandQuery, state.employees]);

  return (
    <div className="min-h-screen w-full bg-[#f3f2ef] text-[#1b1a18]">
      <div className="mx-auto flex max-w-[1460px] gap-4 p-3 sm:p-4 lg:p-6">
        {/* Desktop Floating Bento Sidebar */}
        <aside
          className={cn(
            "sticky top-6 hidden h-[calc(100vh-48px)] shrink-0 flex-col justify-between rounded-[24px] border border-[#e7e4dc] bg-white p-3 transition-all duration-200 lg:flex",
            collapsed ? "w-[82px]" : "w-[244px]"
          )}
        >
          <div className="flex flex-col gap-5">
            {/* Brand */}
            <div className="flex items-center justify-between px-1.5 pt-1">
              <Link
                href="/admin"
                className="flex items-center gap-2.5 overflow-hidden"
              >
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-[14px] bg-[#1b1a18] text-white">
                  <span className="grid grid-cols-2 gap-[3px]">
                    <span className="h-2 w-2 rounded-[3px] bg-[#ff7a29]" />
                    <span className="h-2 w-2 rounded-[3px] bg-white" />
                    <span className="h-2 w-2 rounded-[3px] bg-white/80" />
                    <span className="h-2 w-2 rounded-[3px] bg-[#ffe7b3]" />
                  </span>
                </span>
                {!collapsed && (
                  <div className="leading-tight">
                    <div className="font-display text-lg font-bold tracking-tight text-[#1b1a18]">
                      WorkGrid
                    </div>
                    <div className="text-[11px] font-medium text-[#5c5952]">
                      Bento HR Suite
                    </div>
                  </div>
                )}
              </Link>
              <button
                type="button"
                onClick={() => setCollapsed((c) => !c)}
                aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
                className={cn(
                  "flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-[#e7e4dc] bg-[#f7f6f3] text-[#5c5952] hover:bg-[#e7e4dc] hover:text-[#1b1a18]",
                  collapsed && "hidden"
                )}
              >
                <ChevronLeft className="h-3.5 w-3.5" />
              </button>
            </div>

            {collapsed && (
              <button
                type="button"
                onClick={() => setCollapsed(false)}
                aria-label="Expand sidebar"
                className="mx-auto flex h-8 w-8 items-center justify-center rounded-full border border-[#e7e4dc] bg-[#f7f6f3] text-[#5c5952] hover:bg-[#e7e4dc] hover:text-[#1b1a18]"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
            )}

            {/* Quick search trigger */}
            {!collapsed ? (
              <button
                type="button"
                onClick={() => setCommandOpen(true)}
                className="flex items-center justify-between rounded-[14px] border border-[#e7e4dc] bg-[#f7f6f3] px-3 py-2 text-xs font-medium text-[#5c5952] transition hover:border-[#d6d3cc] hover:text-[#1b1a18]"
              >
                <span className="flex items-center gap-2">
                  <Search className="h-3.5 w-3.5" />
                  Quick jump...
                </span>
                <kbd className="rounded-md border border-[#d6d3cc] bg-white px-1.5 py-0.5 font-mono text-[10px] text-[#5c5952]">
                  ⌘K
                </kbd>
              </button>
            ) : (
              <button
                type="button"
                onClick={() => setCommandOpen(true)}
                aria-label="Quick search"
                className="mx-auto flex h-10 w-10 items-center justify-center rounded-[14px] border border-[#e7e4dc] bg-[#f7f6f3] text-[#5c5952] hover:border-[#d6d3cc] hover:text-[#1b1a18]"
              >
                <Search className="h-4 w-4" />
              </button>
            )}

            {/* Nav links */}
            <nav aria-label="Primary navigation" className="flex flex-col gap-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.href);
                const badgeCount =
                  item.badgeKey === "pending" ? pendingRequests.length : 0;

                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    title={collapsed ? item.label : undefined}
                    className={cn(
                      "group flex items-center gap-3 rounded-full px-3.5 py-2.5 text-sm font-medium transition-all",
                      collapsed && "justify-center px-0",
                      active
                        ? "bg-[#1b1a18] text-white shadow-sm"
                        : "text-[#5c5952] hover:bg-[#f3f2ef] hover:text-[#1b1a18]"
                    )}
                  >
                    <Icon
                      className={cn(
                        "h-[18px] w-[18px] shrink-0",
                        active
                          ? "text-[#ff7a29]"
                          : "text-[#5c5952] group-hover:text-[#1b1a18]"
                      )}
                    />
                    {!collapsed && (
                      <span className="flex-1 truncate">{item.label}</span>
                    )}
                    {!collapsed && badgeCount > 0 && (
                      <span
                        className={cn(
                          "rounded-full px-2 py-0.5 text-[11px] font-semibold tabular-nums",
                          active
                            ? "bg-[#ff7a29] text-[#1b1a18]"
                            : "bg-[#ffe7b3] text-[#8a5a00]"
                        )}
                      >
                        {badgeCount}
                      </span>
                    )}
                  </Link>
                );
              })}
            </nav>
          </div>

          {/* Active User Footer */}
          <div className="space-y-2 border-t border-[#e7e4dc] pt-3">
            {!collapsed ? (
              <>
                <div className="flex items-center gap-2.5 rounded-[16px] bg-[#f7f6f3] p-2.5">
                  <AvatarBadge
                    name={currentUser.name}
                    tone={currentUser.avatarTone}
                    size="sm"
                    statusDot={currentUser.punchState}
                  />
                  <div className="min-w-0 flex-1">
                    <div className="truncate text-sm font-semibold text-[#1b1a18]">
                      {currentUser.name}
                    </div>
                    <div className="truncate text-[11px] text-[#5c5952]">
                      {currentUser.role}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-1.5">
                  <select
                    aria-label="Switch active profile"
                    value={currentUser.id}
                    onChange={(e) => setCurrentUser(e.target.value)}
                    className="min-w-0 flex-1 rounded-full border border-[#e7e4dc] bg-white px-3 py-1.5 text-[11px] font-medium text-[#5c5952] outline-none hover:border-[#d6d3cc]"
                  >
                    {state.employees.map((emp) => (
                      <option key={emp.id} value={emp.id}>
                        View as: {emp.name.split(" ")[0]}
                      </option>
                    ))}
                  </select>
                  <Link
                    href="/login"
                    title="Sign out"
                    className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-[#e7e4dc] bg-white text-[#5c5952] hover:bg-[#ffd9d6] hover:text-[#8f2d27]"
                  >
                    <LogOut className="h-3.5 w-3.5" />
                  </Link>
                </div>
              </>
            ) : (
              <div className="flex flex-col items-center gap-2">
                <AvatarBadge
                  name={currentUser.name}
                  tone={currentUser.avatarTone}
                  size="sm"
                  statusDot={currentUser.punchState}
                />
                <Link
                  href="/login"
                  title="Sign out"
                  className="flex h-8 w-8 items-center justify-center rounded-full border border-[#e7e4dc] bg-[#f7f6f3] text-[#5c5952] hover:bg-[#ffd9d6] hover:text-[#8f2d27]"
                >
                  <LogOut className="h-3.5 w-3.5" />
                </Link>
              </div>
            )}
          </div>
        </aside>

        {/* Main Content Area */}
        <div className="flex min-w-0 flex-1 flex-col gap-4 pb-24 lg:pb-6">
          {/* Mobile Compact Header */}
          <div className="flex items-center justify-between gap-2 rounded-[20px] border border-[#e7e4dc] bg-white px-3.5 py-2.5 lg:hidden">
            <Link href="/admin" className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-[11px] bg-[#1b1a18] text-white">
                <span className="grid grid-cols-2 gap-[2px]">
                  <span className="h-1.5 w-1.5 rounded-[2px] bg-[#ff7a29]" />
                  <span className="h-1.5 w-1.5 rounded-[2px] bg-white" />
                  <span className="h-1.5 w-1.5 rounded-[2px] bg-white/80" />
                  <span className="h-1.5 w-1.5 rounded-[2px] bg-[#ffe7b3]" />
                </span>
              </span>
              <span className="font-display text-base font-bold">WorkGrid</span>
            </Link>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => setCommandOpen(true)}
                aria-label="Search"
                className="flex h-9 w-9 items-center justify-center rounded-full border border-[#e7e4dc] bg-[#f7f6f3] text-[#1b1a18]"
              >
                <Search className="h-4 w-4" />
              </button>
              <Link
                href="/employees/new"
                aria-label="Add employee"
                className="flex h-9 w-9 items-center justify-center rounded-full bg-[#ff7a29] text-[#1b1a18]"
              >
                <UserPlus className="h-4 w-4" />
              </Link>
              <Link
                href="/settings"
                aria-label="Settings"
                className="flex h-9 w-9 items-center justify-center rounded-full border border-[#e7e4dc] bg-[#f7f6f3] text-[#1b1a18]"
              >
                <Settings className="h-4 w-4" />
              </Link>
            </div>
          </div>

          {/* Page Header Bar */}
          {(headerLeft || headerActions) && (
            <header className="flex flex-wrap items-center justify-between gap-4 px-1 pt-1">
              <div className="min-w-0">{headerLeft}</div>
              <div className="flex flex-wrap items-center gap-2">
                {headerActions}
                {/* Notifications trigger */}
                <div className="relative">
                  <button
                    type="button"
                    onClick={() => setNotifOpen((o) => !o)}
                    aria-label="Notifications"
                    className="bento-pill relative flex h-[44px] w-[44px] items-center justify-center border border-[#d6d3cc] bg-white text-[#1b1a18] hover:bg-[#f7f6f3]"
                  >
                    <Bell className="h-4 w-4" />
                    {pendingRequests.length > 0 && (
                      <span className="absolute right-2.5 top-2.5 h-2 w-2 rounded-full bg-[#ff7a29]" />
                    )}
                  </button>

                  {notifOpen && (
                    <div className="absolute right-0 z-40 mt-2 w-80 rounded-[24px] border border-[#e7e4dc] bg-white p-4 shadow-2xl animate-bento-in">
                      <div className="mb-3 flex items-center justify-between">
                        <span className="font-display text-sm font-bold">
                          Pending actions
                        </span>
                        <StatusPill tone="amber">
                          {pendingRequests.length} open
                        </StatusPill>
                      </div>
                      {pendingRequests.length === 0 ? (
                        <p className="py-4 text-center text-xs text-[#5c5952]">
                          All caught up! No pending requests.
                        </p>
                      ) : (
                        <div className="space-y-2 max-h-64 overflow-y-auto">
                          {pendingRequests.slice(0, 5).map((req) => (
                            <Link
                              key={req.id}
                              href="/requests"
                              onClick={() => setNotifOpen(false)}
                              className="block rounded-[14px] bg-[#f7f6f3] p-3 transition hover:bg-[#ebe8e0]"
                            >
                              <div className="flex items-center justify-between gap-2">
                                <span className="text-xs font-semibold text-[#1b1a18]">
                                  {req.employeeName}
                                </span>
                                <span className="text-[10px] text-[#5c5952]">
                                  {req.submittedAt}
                                </span>
                              </div>
                              <div className="mt-0.5 text-xs text-[#5c5952]">
                                {req.type} · {req.duration}
                              </div>
                            </Link>
                          ))}
                        </div>
                      )}
                      <Link
                        href="/requests"
                        onClick={() => setNotifOpen(false)}
                        className="mt-3 flex w-full items-center justify-center gap-1 rounded-full bg-[#1b1a18] py-2 text-xs font-semibold text-white hover:bg-[#2f2d29]"
                      >
                        Open pipeline <ArrowUpRight className="h-3.5 w-3.5" />
                      </Link>
                    </div>
                  )}
                </div>
              </div>
            </header>
          )}

          {/* Page Content */}
          <main className="flex flex-col gap-4">{children}</main>
        </div>
      </div>

      {/* Mobile Floating Pill Dock (inspired by Lumen v42 phone dock, Bento styled) */}
      <nav
        aria-label="Mobile navigation dock"
        className="fixed bottom-4 left-1/2 z-40 flex -translate-x-1/2 items-center gap-1 rounded-full border border-[#2f2d29] bg-[#1b1a18] p-1.5 shadow-2xl lg:hidden"
      >
        {MOBILE_DOCK_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = isActive(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-1.5 rounded-full px-3.5 py-2 text-xs font-semibold transition-all",
                active
                  ? "bg-[#ff7a29] text-[#1b1a18]"
                  : "text-[#c9c6bf] hover:text-white"
              )}
            >
              <Icon className="h-4 w-4" />
              {active && <span>{item.shortLabel}</span>}
            </Link>
          );
        })}
      </nav>

      {/* Global Command Palette (⌘K) */}
      {commandOpen && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center bg-[#1b1a18]/35 p-4 pt-[12vh] backdrop-blur-[2px]"
          onClick={() => setCommandOpen(false)}
          role="dialog"
          aria-modal="true"
          aria-label="Quick command palette"
        >
          <div
            className="w-full max-w-lg overflow-hidden rounded-[24px] border border-[#e7e4dc] bg-white shadow-2xl animate-bento-in"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-3 border-b border-[#e7e4dc] px-4 py-3.5">
              <Search className="h-4 w-4 text-[#5c5952]" />
              <input
                autoFocus
                type="text"
                value={commandQuery}
                onChange={(e) => setCommandQuery(e.target.value)}
                placeholder="Jump to page or search employees..."
                className="flex-1 bg-transparent text-sm text-[#1b1a18] placeholder:text-[#9a968e] outline-none"
              />
              <button
                type="button"
                onClick={() => setCommandOpen(false)}
                aria-label="Close search"
                className="flex h-7 w-7 items-center justify-center rounded-full bg-[#f7f6f3] text-[#5c5952] hover:bg-[#e7e4dc]"
              >
                <X className="h-3.5 w-3.5" />
              </button>
            </div>
            <div className="max-h-[60vh] overflow-y-auto p-3 space-y-3">
              <div>
                <div className="px-2 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-[#5c5952]">
                  Pages
                </div>
                <div className="space-y-1">
                  {filteredNav.map((item) => {
                    const Icon = item.icon;
                    return (
                      <button
                        key={item.href}
                        type="button"
                        onClick={() => {
                          setCommandOpen(false);
                          setCommandQuery("");
                          router.push(item.href);
                        }}
                        className="flex w-full items-center justify-between rounded-[14px] px-3 py-2.5 text-left text-sm font-medium text-[#1b1a18] hover:bg-[#f3f2ef]"
                      >
                        <span className="flex items-center gap-2.5">
                          <Icon className="h-4 w-4 text-[#5c5952]" />
                          {item.label}
                        </span>
                        <span className="text-xs text-[#9a968e]">{item.href}</span>
                      </button>
                    );
                  })}
                </div>
              </div>

              {filteredEmployees.length > 0 && (
                <div>
                  <div className="px-2 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-[#5c5952]">
                    Employees
                  </div>
                  <div className="space-y-1">
                    {filteredEmployees.map((emp) => (
                      <button
                        key={emp.id}
                        type="button"
                        onClick={() => {
                          setCommandOpen(false);
                          setCommandQuery("");
                          router.push(`/employees?selected=${emp.id}`);
                        }}
                        className="flex w-full items-center justify-between rounded-[14px] px-3 py-2 text-left hover:bg-[#f3f2ef]"
                      >
                        <span className="flex items-center gap-2.5">
                          <AvatarBadge
                            name={emp.name}
                            tone={emp.avatarTone}
                            size="sm"
                          />
                          <span>
                            <span className="block text-sm font-medium text-[#1b1a18]">
                              {emp.name}
                            </span>
                            <span className="block text-xs text-[#5c5952]">
                              {emp.role} · {emp.department}
                            </span>
                          </span>
                        </span>
                        <span className="text-xs font-mono text-[#9a968e]">
                          {emp.code}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
