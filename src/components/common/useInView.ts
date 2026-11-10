"use client";
import { useState, useEffect, useRef, RefObject } from "react";

export function useInView<T extends HTMLElement = HTMLDivElement>(
  options: IntersectionObserverInit = { rootMargin: "250px 0px" },
  initialInView = false
): [RefObject<T>, boolean, boolean] {
  const containerRef = useRef<T>(null);
  const [isInView, setIsInView] = useState<boolean>(initialInView);
  const [hasEntered, setHasEntered] = useState<boolean>(initialInView);

  const rootMargin = options.rootMargin || "250px 0px";
  const threshold = options.threshold;

  useEffect(() => {
    const el = containerRef.current;
    if (!el || typeof IntersectionObserver === "undefined") {
      setIsInView(true);
      setHasEntered(true);
      return;
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        const isIntersecting = entry.isIntersecting;
        setIsInView(isIntersecting);
        if (isIntersecting) {
          setHasEntered(true);
        }
      },
      { rootMargin, threshold }
    );

    observer.observe(el);

    return () => {
      observer.disconnect();
    };
  }, [rootMargin, threshold]);

  return [containerRef, isInView, hasEntered];
}
