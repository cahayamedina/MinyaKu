const rawApiUrl =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const API_BASE_URL = rawApiUrl
  .replace(/\/+$/, "")
  .replace(
    /^https:\/\/minya-ku-myua-[a-z0-9]+-minya-ku\.vercel\.app$/i,
    "https://minya-ku-myua.vercel.app"
  );

