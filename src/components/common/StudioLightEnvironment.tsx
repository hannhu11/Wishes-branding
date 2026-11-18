"use client";
import React from "react";
import { Environment, Lightformer } from "@react-three/drei";

/**
 * Instant Zero-Network Procedural Studio HDRI Environment.
 * Replaces external `preset="studio"` HDRI downloads that can stall Suspense on first paint.
 */
export default function StudioLightEnvironment() {
  return (
    <Environment resolution={128} frames={1}>
      <group rotation={[-Math.PI / 3, 0, 1]}>
        <Lightformer
          form="circle"
          intensity={2.4}
          color="#FFF8F0"
          rotation-x={Math.PI / 2}
          position={[0, 5, -3]}
          scale={[10, 10, 1]}
        />
        <Lightformer
          form="rect"
          intensity={1.6}
          color="#FFEAF4"
          rotation-y={Math.PI / 2}
          position={[-5, 2, 1]}
          scale={[8, 4, 1]}
        />
        <Lightformer
          form="rect"
          intensity={1.4}
          color="#E5F7FD"
          rotation-y={-Math.PI / 2}
          position={[5, 2, 1]}
          scale={[8, 4, 1]}
        />
        <Lightformer
          form="ring"
          intensity={1.1}
          color="#FFFDF8"
          rotation-x={-Math.PI / 2}
          position={[0, -4, 0]}
          scale={[10, 10, 1]}
        />
      </group>
    </Environment>
  );
}
