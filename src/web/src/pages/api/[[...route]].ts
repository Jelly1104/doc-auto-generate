import type { NextApiRequest, NextApiResponse } from "next";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse
) {
  try {
    // Extract pathname from the request
    const { route } = req.query;
    const pathname = Array.isArray(route) ? route.join("/") : route || "";

    // Build URL with query parameters
    const queryString = new URLSearchParams(
      req.query as Record<string, string>
    ).toString();
    const url = `${API_BASE_URL}/${pathname}${
      queryString ? `?${queryString}` : ""
    }`;

    // Forward the request to the backend
    const response = await fetch(url, {
      method: req.method || "GET",
      headers: {
        "Content-Type": "application/json",
      },
      body: req.method !== "GET" ? JSON.stringify(req.body) : undefined,
    });

    const data = await response.json();
    return res.status(response.status).json(data);
  } catch (error) {
    console.error("API proxy error:", error);
    return res.status(500).json({ error: "API 요청 실패" });
  }
}
