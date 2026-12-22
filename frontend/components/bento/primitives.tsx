"use client";

import { useEffect, useState, type ReactNode } from "react";
import { X } from "lucide-react";
import { AVATAR_TONE_CLASSES } from "@/lib/seed-data";
import type { AvatarTone } from "@/lib/types";
import { cn, getInitials } from "@/lib/utils";

export function AvatarBadge({
  name,
  tone = "ink",
  size = "md",
  statusDot,
  className,
}: {
  name: string;
  tone?: AvatarTone;
  size?: "sm" | "md" | "lg" | "xl";
  statusDot?: "in" | "out" | "idle";
  className?: string;
}) {
  const sizes = {
    sm: "h-8 w-8 text-xs",
    md: "h-10 w-10 text-sm",
    lg: "h-12 w-12 text-base",
    xl: "h-16 w-16 text-xl",
  };
  const dotColor =
    statusDot === "in"
      ? "bg-[#1f6a33]"
      : statusDot === "out"
        ? "bg-[#c48200]"
        : "bg-[#c9c6bf]";

  return (
    <div className={cn("relative shrink-0", className)}>
      <div
        className={cn(
          "flex items-center justify-center rounded-full font-display font-bold select-none",
          sizes[size],
          AVATAR_TONE_CLASSES[tone] ?? AVATAR_TONE_CLASSES.ink
        )}
      >
        {getInitials(name)}
      </div>
      {statusDot && (
        <span
          className={cn(
            "absolute -right-0.5 -bottom-0.5 h-3 w-3 rounded-full border-2 border-white",
            dotColor
          )}
          title={
            statusDot === "in"
              ? "Punched in"
              : statusDot === "out"
                ? "Punched out"
                : "Not punched in"
          }
        />
      )}
    </div>
  );
}

export function StatusPill({
  children,
  tone = "neutral",
  className,
}: {
  children: ReactNode;
  tone?: "neutral" | "mint" | "blush" | "amber" | "sky" | "orange" | "ink";
  className?: string;
}) {
  const tones = {
    neutral: "bg-[#f3f2ef] text-[#5c5952] border-[#e7e4dc]",
    mint: "bg-[#d8f0dc] text-[#1f6a33] border-[#c2e4c7]",
    blush: "bg-[#ffd9d6] text-[#8f2d27] border-[#f4c0bc]",
    amber: "bg-[#ffe7b3] text-[#8a5a00] border-[#f0d18c]",
    sky: "bg-[#dce8f7] text-[#1e4d82] border-[#c1d5ee]",
    orange: "bg-[#ff7a29]/18 text-[#9a3c00] border-[#ff7a29]/30",
    ink: "bg-[#1b1a18] text-white border-[#1b1a18]",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium whitespace-nowrap",
        tones[tone],
        className
      )}
    >
      {children}
    </span>
  );
}

export function BentoModal({
  open,
  onClose,
  title,
  subtitle,
  children,
  maxWidth = "max-w-lg",
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  subtitle?: string;
  children: ReactNode;
  maxWidth?: string;
}) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#1b1a18]/35 p-4 backdrop-blur-[2px]"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label={title}
    >
      <div
        className={cn(
          "w-full rounded-[28px] border border-[#e7e4dc] bg-white p-6 shadow-2xl animate-bento-in max-h-[90vh] overflow-y-auto",
          maxWidth
        )}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-5 flex items-start justify-between gap-4">
          <div>
            <h2 className="font-display text-xl font-bold text-[#1b1a18]">
              {title}
            </h2>
            {subtitle && (
              <p className="mt-1 text-sm text-[#5c5952]">{subtitle}</p>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close modal"
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[#d6d3cc] bg-[#f7f6f3] text-[#1b1a18] hover:bg-[#e7e4dc] bento-pill"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}

export function BentoDrawer({
  open,
  onClose,
  title,
  subtitle,
  children,
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  subtitle?: string;
  children: ReactNode;
}) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-[#1b1a18]/30 backdrop-blur-[2px]"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label={title}
    >
      <div
        className="flex h-full w-full max-w-md flex-col border-l border-[#e7e4dc] bg-[#f3f2ef] shadow-2xl animate-drawer-in"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4 border-b border-[#e7e4dc] bg-white px-6 py-5">
          <div>
            <h2 className="font-display text-xl font-bold text-[#1b1a18]">
              {title}
            </h2>
            {subtitle && (
              <p className="mt-0.5 text-sm text-[#5c5952]">{subtitle}</p>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close drawer"
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[#d6d3cc] bg-[#f7f6f3] text-[#1b1a18] hover:bg-[#e7e4dc] bento-pill"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-6 space-y-4">{children}</div>
      </div>
    </div>
  );
}

export function LiveClock({ className }: { className?: string }) {
  const [time, setTime] = useState("18:22");

  useEffect(() => {
    const tick = () => {
      const now = new Date();
      setTime(
        `${String(now.getHours()).padStart(2, "0")}:${String(
          now.getMinutes()
        ).padStart(2, "0")}`
      );
    };
    tick();
    const id = window.setInterval(tick, 10000);
    return () => window.clearInterval(id);
  }, []);

  return <span className={cn("tabular-nums", className)}>{time}</span>;
}

export function BentoInputLabel({
  htmlFor,
  children,
  required,
}: {
  htmlFor: string;
  children: ReactNode;
  required?: boolean;
}) {
  return (
    <label
      htmlFor={htmlFor}
      className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-[#5c5952]"
    >
      {children}
      {required && <span className="ml-0.5 text-[#c43b31]">*</span>}
    </label>
  );
}

export const BENTO_INPUT_CLASS =
  "w-full rounded-[14px] border border-[#d6d3cc] bg-white px-3.5 py-2.5 text-sm text-[#1b1a18] placeholder:text-[#9a968e] outline-none transition focus:border-[#1b1a18] focus:ring-2 focus:ring-[#1b1a18]/10";
