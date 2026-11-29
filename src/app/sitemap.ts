import type { MetadataRoute } from "next";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const lastModified = new Date("2026-11-23T00:00:00.000Z");

  return [
    {
      url: "https://wishesvn.store/",
      lastModified,
      changeFrequency: "daily",
      priority: 1.0,
    },
    {
      url: "https://wishesvn.store/about/",
      lastModified,
      changeFrequency: "weekly",
      priority: 0.9,
    },
    {
      url: "https://wishesvn.store/menu/",
      lastModified,
      changeFrequency: "daily",
      priority: 0.95,
    },
    {
      url: "https://wishesvn.store/cake-lab/",
      lastModified,
      changeFrequency: "weekly",
      priority: 0.9,
    },
    {
      url: "https://wishesvn.store/packaging/",
      lastModified,
      changeFrequency: "weekly",
      priority: 0.9,
    },
    {
      url: "https://wishesvn.store/wish-club/",
      lastModified,
      changeFrequency: "weekly",
      priority: 0.85,
    },
  ];
}
