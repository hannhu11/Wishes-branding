"use client";
import React, { useState, useEffect, useRef } from "react";
import { Volume2, VolumeX } from "lucide-react";

export default function AudioPlayer() {
  const [isPlaying, setIsPlaying] = useState(false);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  const playChimeNote = () => {
    if (!audioCtxRef.current || audioCtxRef.current.state !== "running") return;
    const ctx = audioCtxRef.current;
    const notes = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5];
    const freq = notes[Math.floor(Math.random() * notes.length)];

    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq, ctx.currentTime);
    gain.gain.setValueAtTime(0.001, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.035, ctx.currentTime + 0.1);
    gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 2.4);

    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 2.5);
  };

  const toggleSound = async () => {
    if (!audioCtxRef.current) {
      const AudioCtx =
        window.AudioContext ||
        (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      audioCtxRef.current = new AudioCtx();
    }
    if (audioCtxRef.current.state === "suspended") {
      await audioCtxRef.current.resume();
    }

    if (!isPlaying) {
      setIsPlaying(true);
      playChimeNote();
      intervalRef.current = setInterval(() => {
        if (Math.random() > 0.3) playChimeNote();
      }, 1800);
    } else {
      setIsPlaying(false);
      if (intervalRef.current) clearInterval(intervalRef.current);
    }
  };

  useEffect(() => {
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, []);

  return (
    <button
      type="button"
      onClick={toggleSound}
      aria-label="Bật hoặc tắt nhạc chuông dịu nhẹ"
      className="fixed bottom-4 right-4 sm:bottom-6 sm:right-6 z-40 flex items-center gap-2 p-2.5 sm:px-3.5 sm:py-2 rounded-full bg-white border border-[#FE82DE] text-[#1E1B18] text-xs font-bold shadow-md hover:border-[#FF2E9B] hover:text-[#FF2E9B] transition-all"
    >
      {isPlaying ? (
        <>
          <Volume2 className="w-4 h-4 text-[#FF2E9B]" />
          <span className="hidden sm:inline">Lofi Chimes: Bật</span>
        </>
      ) : (
        <>
          <VolumeX className="w-4 h-4 text-[#4A3B32]" />
          <span className="hidden sm:inline">Âm thanh</span>
        </>
      )}
    </button>
  );
}
