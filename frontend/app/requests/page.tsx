"use client";

import { useMemo, useState, type DragEvent } from "react";
import { ArrowLeft, ArrowRight, Plus, Search, Trash2 } from "lucide-react";
import { AppShell } from "@/components/bento/app-shell";
import { AvatarBadge, StatusPill } from "@/components/bento/primitives";
import { RequestModal } from "@/components/bento/request-modal";
import { useWorkspace } from "@/lib/workspace-context";
import type { RequestStage, RequestType } from "@/lib/types";
import { formatShortDate } from "@/lib/utils";

const COLUMNS: {
  id: RequestStage;
  title: string;
  subtitle: string;
  headerBg: string;
  countBg: string;
}[] = [
  {
    id: "pending",
    title: "Pending",
    subtitle: "Needs triage",
    headerBg: "bg-[#ffe7b3]",
    countBg: "bg-[#8a5a00]/15 text-[#8a5a00]",
  },
  {
    id: "review",
    title: "Under Review",
    subtitle: "Manager check",
    headerBg: "bg-[#dce8f7]",
    countBg: "bg-[#1e4d82]/15 text-[#1e4d82]",
  },
  {
    id: "approved",
    title: "Approved",
    subtitle: "Synced to calendar",
    headerBg: "bg-[#d8f0dc]",
    countBg: "bg-[#1f6a33]/15 text-[#1f6a33]",
  },
  {
    id: "declined",
    title: "Declined",
    subtitle: "Closed",
    headerBg: "bg-[#ffd9d6]",
    countBg: "bg-[#8f2d27]/15 text-[#8f2d27]",
  },
];

const TYPE_FILTERS: ("All" | RequestType)[] = [
  "All",
  "Annual Leave",
  "Sick Leave",
  "Punch Exemption",
  "WFH Request",
  "Half Day",
];

export default function RequestsPipelinePage() {
  const { state, moveRequestStage, deleteRequest } = useWorkspace();
  const [typeFilter, setTypeFilter] = useState<"All" | RequestType>("All");
  const [query, setQuery] = useState("");
  const [draggingId, setDraggingId] = useState<string | null>(null);
  const [dragOverCol, setDragOverCol] = useState<RequestStage | null>(null);
  const [modalOpen, setModalOpen] = useState(false);

  const filteredRequests = useMemo(() => {
    const q = query.trim().toLowerCase();
    return state.requests.filter((req) => {
      if (typeFilter !== "All" && req.type !== typeFilter) return false;
      if (
        q &&
        !req.employeeName.toLowerCase().includes(q) &&
        !req.reason.toLowerCase().includes(q) &&
        !req.department.toLowerCase().includes(q)
      ) {
        return false;
      }
      return true;
    });
  }, [state.requests, typeFilter, query]);

  const stageOrder: RequestStage[] = ["pending", "review", "approved", "declined"];

  function handleDragStart(e: DragEvent<HTMLDivElement>, id: string) {
    setDraggingId(id);
    e.dataTransfer.setData("text/plain", id);
    e.dataTransfer.effectAllowed = "move";
  }

  function handleDragOver(e: DragEvent<HTMLDivElement>, col: RequestStage) {
    e.preventDefault();
    e.dataTransfer.dropEffect = "move";
    if (dragOverCol !== col) setDragOverCol(col);
  }

  function handleDrop(e: DragEvent<HTMLDivElement>, col: RequestStage) {
    e.preventDefault();
    const id = e.dataTransfer.getData("text/plain") || draggingId;
    if (id) {
      moveRequestStage(id, col);
    }
    setDraggingId(null);
    setDragOverCol(null);
  }

  return (
    <AppShell
      headerLeft={
        <div>
          <div className="text-sm font-medium text-[#5c5952]">
            Drag cards between columns to update approval status
          </div>
          <h1 className="mt-1 font-display text-3xl sm:text-[34px] font-bold leading-tight tracking-tight text-[#1b1a18]">
            Leave &amp; exemptions pipeline
          </h1>
        </div>
      }
      headerActions={
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="bento-pill inline-flex min-h-[44px] items-center gap-2 bg-[#ff7a29] px-5 text-sm font-semibold text-[#1b1a18] hover:bg-[#f26b17]"
        >
          <Plus className="h-4 w-4" />
          New request
        </button>
      }
    >
      {/* Filters & Search Bento Strip */}
      <section className="flex flex-wrap items-center justify-between gap-3 rounded-[24px] border border-[#e7e4dc] bg-white p-4 animate-bento-in">
        <div className="flex flex-wrap items-center gap-1.5">
          {TYPE_FILTERS.map((type) => (
            <button
              key={type}
              type="button"
              onClick={() => setTypeFilter(type)}
              className={`bento-pill px-3.5 py-1.5 text-xs font-semibold transition ${
                typeFilter === type
                  ? "bg-[#1b1a18] text-white"
                  : "bg-[#f7f6f3] text-[#5c5952] hover:bg-[#e7e4dc] hover:text-[#1b1a18]"
              }`}
            >
              {type}
            </button>
          ))}
        </div>

        <div className="relative w-full sm:w-64">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-[#9a968e]" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search employee or reason..."
            className="w-full rounded-full border border-[#d6d3cc] bg-[#f7f6f3] py-2 pl-10 pr-4 text-xs text-[#1b1a18] placeholder:text-[#9a968e] outline-none focus:border-[#1b1a18] focus:bg-white"
          />
        </div>
      </section>

      {/* Drag-and-Drop Kanban Columns */}
      <section className="grid grid-cols-1 gap-4 md:grid-cols-2 2xl:grid-cols-4">
        {COLUMNS.map((col, colIdx) => {
          const cards = filteredRequests.filter((r) => r.stage === col.id);
          const isOver = dragOverCol === col.id;

          return (
            <div
              key={col.id}
              onDragOver={(e) => handleDragOver(e, col.id)}
              onDragLeave={() => {
                if (dragOverCol === col.id) setDragOverCol(null);
              }}
              onDrop={(e) => handleDrop(e, col.id)}
              className={`flex min-h-[420px] flex-col gap-3 rounded-[24px] border p-3.5 transition ${
                isOver
                  ? "border-2 border-[#1b1a18] bg-[#eae6dd]"
                  : "border-[#e7e4dc] bg-white/80"
              }`}
            >
              {/* Column Header */}
              <div
                className={`flex items-center justify-between rounded-[18px] px-4 py-3 ${col.headerBg}`}
              >
                <div>
                  <h2 className="font-display text-base font-bold text-[#1b1a18]">
                    {col.title}
                  </h2>
                  <p className="text-[11px] text-[#5c5952]">{col.subtitle}</p>
                </div>
                <span
                  className={`rounded-full px-2.5 py-1 text-xs font-bold tabular-nums ${col.countBg}`}
                >
                  {cards.length}
                </span>
              </div>

              {/* Cards */}
              <div className="flex flex-1 flex-col gap-2.5">
                {cards.length === 0 ? (
                  <div className="flex flex-1 items-center justify-center rounded-[18px] border border-dashed border-[#d6d3cc] p-6 text-center text-xs text-[#9a968e]">
                    Drop requests here
                  </div>
                ) : (
                  cards.map((req) => {
                    const emp = state.employees.find(
                      (e) => e.id === req.employeeId
                    );
                    const isDragging = draggingId === req.id;
                    return (
                      <div
                        key={req.id}
                        draggable
                        onDragStart={(e) => handleDragStart(e, req.id)}
                        onDragEnd={() => {
                          setDraggingId(null);
                          setDragOverCol(null);
                        }}
                        className={`cursor-grab active:cursor-grabbing rounded-[18px] border border-[#e7e4dc] bg-white p-4 shadow-xs transition hover:border-[#1b1a18]/30 hover:shadow-md ${
                          isDragging ? "opacity-45 scale-[0.98]" : ""
                        }`}
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div className="flex items-center gap-2.5 min-w-0">
                            <AvatarBadge
                              name={req.employeeName}
                              tone={emp?.avatarTone ?? "ink"}
                              size="sm"
                            />
                            <div className="min-w-0">
                              <div className="truncate text-sm font-semibold text-[#1b1a18]">
                                {req.employeeName}
                              </div>
                              <div className="truncate text-[11px] text-[#5c5952]">
                                {req.department} · {req.submittedAt}
                              </div>
                            </div>
                          </div>
                          <button
                            type="button"
                            onClick={() => deleteRequest(req.id)}
                            aria-label="Delete request"
                            className="rounded-full p-1 text-[#9a968e] hover:bg-[#ffd9d6] hover:text-[#8f2d27]"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </div>

                        <div className="mt-3 flex flex-wrap items-center gap-1.5">
                          <StatusPill
                            tone={
                              req.type === "Punch Exemption"
                                ? "orange"
                                : req.type === "WFH Request"
                                  ? "sky"
                                  : "neutral"
                            }
                          >
                            {req.type}
                          </StatusPill>
                          {req.priority === "urgent" && (
                            <StatusPill tone="blush">Urgent</StatusPill>
                          )}
                        </div>

                        <p className="mt-2.5 text-xs leading-relaxed text-[#5c5952]">
                          {req.reason}
                        </p>

                        <div className="mt-3 flex items-center justify-between border-t border-[#f3f2ef] pt-2.5">
                          <span className="text-[11px] font-semibold text-[#1b1a18] tabular-nums">
                            {formatShortDate(req.startDate)}
                            {req.endDate !== req.startDate
                              ? ` – ${formatShortDate(req.endDate)}`
                              : ""}{" "}
                            <span className="font-normal text-[#5c5952]">
                              ({req.duration})
                            </span>
                          </span>

                          <div className="flex items-center gap-1">
                            {colIdx > 0 && (
                              <button
                                type="button"
                                onClick={() =>
                                  moveRequestStage(req.id, stageOrder[colIdx - 1])
                                }
                                title={`Move to ${stageOrder[colIdx - 1]}`}
                                className="flex h-6 w-6 items-center justify-center rounded-full border border-[#e7e4dc] bg-[#f7f6f3] text-[#1b1a18] hover:bg-[#1b1a18] hover:text-white"
                              >
                                <ArrowLeft className="h-3 w-3" />
                              </button>
                            )}
                            {colIdx < stageOrder.length - 1 && (
                              <button
                                type="button"
                                onClick={() =>
                                  moveRequestStage(req.id, stageOrder[colIdx + 1])
                                }
                                title={`Move to ${stageOrder[colIdx + 1]}`}
                                className="flex h-6 w-6 items-center justify-center rounded-full border border-[#e7e4dc] bg-[#f7f6f3] text-[#1b1a18] hover:bg-[#1b1a18] hover:text-white"
                              >
                                <ArrowRight className="h-3 w-3" />
                              </button>
                            )}
                          </div>
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            </div>
          );
        })}
      </section>

      <RequestModal open={modalOpen} onClose={() => setModalOpen(false)} />
    </AppShell>
  );
}
