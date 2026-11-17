"use client";
import React, { useEffect, useRef, useState } from "react";
import { Star } from "lucide-react";

export default function CustomCursor() {
  const cursorRef = useRef<HTMLDivElement>(null);
  const dotRef = useRef<HTMLDivElement>(null);
  const badgeRef = useRef<HTMLSpanElement>(null);
  const [isVisible, setIsVisible] = useState(false);
  const posRef = useRef({ x: -100, y: -100 });
  const rafIdRef = useRef<number | null>(null);
  const isHoveringRef = useRef(false);
  const lastCheckTimeRef = useRef(0);

  useEffect(() => {
    // Only enable on fine pointer devices (desktop mouse)
    if (typeof window === "undefined" || window.matchMedia("(pointer: coarse)").matches) return;

    setIsVisible(true);

    const updatePosition = () => {
      if (cursorRef.current) {
        cursorRef.current.style.transform = `translate3d(${posRef.current.x}px, ${posRef.current.y}px, 0) translate(-50%, -50%)`;
      }
      rafIdRef.current = null;
    };

    const onMouseMove = (e: MouseEvent) => {
      posRef.current.x = e.clientX;
      posRef.current.y = e.clientY;

      if (!rafIdRef.current) {
        rafIdRef.current = requestAnimationFrame(updatePosition);
      }

      // Throttle hover checks to once every 60ms to avoid DOM traversal overhead
      const now = performance.now();
      if (now - lastCheckTimeRef.current > 60) {
        lastCheckTimeRef.current = now;
        const target = e.target as HTMLElement | null;
        const hovering = !!(
          target &&
          (target.closest("button") ||
            target.closest("a") ||
            target.closest("input") ||
            target.closest("[data-cursor='pointer']"))
        );

        if (hovering !== isHoveringRef.current) {
          isHoveringRef.current = hovering;
          if (dotRef.current) {
            if (hovering) {
              dotRef.current.className =
                "rounded-full border transition-all duration-200 w-11 h-11 bg-wishes-magenta/25 scale-110 border-wishes-magenta shadow-magenta backdrop-blur-[2px] flex items-center justify-center";
            } else {
              dotRef.current.className =
                "rounded-full border transition-all duration-200 w-6 h-6 bg-wishes-yellow/40 scale-100 border-wishes-magenta/60 shadow-sm flex items-center justify-center";
            }
          }
          if (badgeRef.current) {
            badgeRef.current.style.display = hovering ? "block" : "none";
          }
        }
      }
    };

    window.addEventListener("mousemove", onMouseMove, { passive: true });
    return () => {
      window.removeEventListener("mousemove", onMouseMove);
      if (rafIdRef.current) cancelAnimationFrame(rafIdRef.current);
    };
  }, []);

  if (!isVisible) return null;

  return (
    <div
      ref={cursorRef}
      className="fixed pointer-events-none z-50 top-0 left-0 will-change-transform"
      style={{ transform: "translate3d(-100px, -100px, 0) translate(-50%, -50%)" }}
    >
      <div
        ref={dotRef}
        className="rounded-full border transition-all duration-200 w-6 h-6 bg-wishes-yellow/40 scale-100 border-wishes-magenta/60 shadow-sm flex items-center justify-center"
      >
        <Star className="w-2.5 h-2.5 text-wishes-magenta fill-wishes-magenta select-none" />
      </div>
      <span
        ref={badgeRef}
        style={{ display: "none" }}
        className="absolute -top-3.5 left-7 px-2 py-0.5 rounded-full bg-wishes-magenta text-white text-[9px] font-black uppercase tracking-wider whitespace-nowrap shadow-sm flex items-center gap-1"
      >
        Make a Wish!
        <Star className="w-2 h-2 text-wishes-yellow fill-wishes-yellow inline" />
      </span>
    </div>
  );
}
