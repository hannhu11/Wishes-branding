"use client";
import React, { useEffect, useRef, useState } from "react";
import { WishesStarIcon } from "@/components/icons/WishesIcons";

export default function CustomCursor() {
  const cursorRef = useRef<HTMLDivElement>(null);
  const dotRef = useRef<HTMLDivElement>(null);
  const [isVisible, setIsVisible] = useState(false);
  const posRef = useRef({ x: -100, y: -100 });
  const rafIdRef = useRef<number | null>(null);
  const isHoveringRef = useRef(false);
  const lastCheckTimeRef = useRef(0);
  const hasMovedRef = useRef(false);

  useEffect(() => {
    if (
      typeof window === "undefined" ||
      window.matchMedia("(pointer: coarse)").matches ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
    ) {
      return;
    }

    const updatePosition = () => {
      if (cursorRef.current) {
        cursorRef.current.style.transform = `translate3d(${posRef.current.x}px, ${posRef.current.y}px, 0) translate(-50%, -50%)`;
      }
      rafIdRef.current = null;
    };

    const onMouseMove = (e: MouseEvent) => {
      posRef.current.x = e.clientX;
      posRef.current.y = e.clientY;
      if (!hasMovedRef.current) {
        hasMovedRef.current = true;
        setIsVisible(true);
      }

      if (!rafIdRef.current) {
        rafIdRef.current = requestAnimationFrame(updatePosition);
      }

      const now = performance.now();
      if (now - lastCheckTimeRef.current > 60) {
        lastCheckTimeRef.current = now;
        const target = e.target as HTMLElement | null;
        const hovering = !!(
          target &&
          (target.closest("button") ||
            target.closest("a") ||
            target.closest("input"))
        );

        if (hovering !== isHoveringRef.current) {
          isHoveringRef.current = hovering;
          if (dotRef.current) {
            dotRef.current.className = hovering
              ? "rounded-full border-2 transition-all duration-200 w-9 h-9 bg-[#FF2E9B]/15 scale-110 border-[#FF2E9B] flex items-center justify-center"
              : "rounded-full border transition-all duration-200 w-6 h-6 bg-[#FFF96D]/60 scale-100 border-[#FF2E9B]/60 flex items-center justify-center";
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
        className="rounded-full border transition-all duration-200 w-6 h-6 bg-[#FFF96D]/60 scale-100 border-[#FF2E9B]/60 flex items-center justify-center"
      >
        <WishesStarIcon size={11} className="text-[#FF2E9B] select-none" />
      </div>
    </div>
  );
}
