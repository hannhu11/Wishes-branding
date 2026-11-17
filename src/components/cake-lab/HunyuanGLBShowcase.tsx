"use client";

import React, { useMemo } from "react";
import { Environment, useGLTF } from "@react-three/drei";
import * as THREE from "three";

export interface HunyuanModelEntry {
  id: string;
  label: string;
  url: string;
  scaleSize: number;
}

export const HUNYUAN_3D_MODELS: HunyuanModelEntry[] = [
  { id: "hero-cake", label: "Signature Lambeth Cake", url: "/models/v2/hero-signature-cake.glb", scaleSize: 2.35 },
  { id: "cat-y2k", label: "Mascot Mèo Y2K", url: "/models/v2/mascot-cat-y2k.glb", scaleSize: 2.15 },
  { id: "puppy-bow", label: "Mascot Cún Nơ Xanh", url: "/models/v2/mascot-puppy-bow.glb", scaleSize: 2.15 },
  { id: "bunny-cream", label: "Mascot Thỏ Kem Dâu", url: "/models/v2/mascot-bunny-cream.glb", scaleSize: 2.2 },
  { id: "bear-blanket", label: "Mascot Gấu Chăn Ấm", url: "/models/v2/mascot-bear-blanket.glb", scaleSize: 2.1 },
  { id: "croissant-bow", label: "Croissant Nơ Lụa", url: "/models/v2/pastry-croissant-bow.glb", scaleSize: 2.0 },
  { id: "cinnamon-roll", label: "Cinnamon Roll Sao", url: "/models/v2/pastry-cinnamon-roll.glb", scaleSize: 1.95 },
  { id: "egg-tart", label: "Custard Egg Tart", url: "/models/v2/pastry-egg-tart.glb", scaleSize: 1.9 },
];

export default function HunyuanGLBShowcase({ modelUrl, targetSize = 2.2 }: { modelUrl: string; targetSize?: number }) {
  const { scene } = useGLTF(modelUrl);

  const normalized = useMemo(() => {
    const clone = scene.clone(true);
    const box = new THREE.Box3().setFromObject(clone);
    const size = new THREE.Vector3();
    const center = new THREE.Vector3();
    box.getSize(size);
    box.getCenter(center);
    const maxDim = Math.max(size.x, size.y, size.z, 0.001);
    const s = targetSize / maxDim;
    clone.position.set(-center.x * s, -box.min.y * s - 0.55, -center.z * s);
    clone.scale.setScalar(s);
    clone.traverse((child) => {
      if ((child as THREE.Mesh).isMesh) {
        const mesh = child as THREE.Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
      }
    });
    return clone;
  }, [scene, targetSize]);

  return (
    <group>
      <Environment preset="studio" />
      {/* Porcelain Studio Pedestal */}
      <mesh position={[0, -0.64, 0]} receiveShadow>
        <cylinderGeometry args={[1.65, 1.78, 0.14, 64]} />
        <meshStandardMaterial color="#FFFDF9" roughness={0.22} metalness={0.04} />
      </mesh>
      <mesh position={[0, -0.78, 0]}>
        <cylinderGeometry args={[0.72, 1.05, 0.18, 48]} />
        <meshStandardMaterial color="#F7EFE6" roughness={0.32} />
      </mesh>
      <primitive object={normalized} />
    </group>
  );
}
