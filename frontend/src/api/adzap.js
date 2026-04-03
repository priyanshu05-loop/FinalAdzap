const API_BASE = "http://localhost:8000";

/**
 * Generate ad from text prompt
 * @param {string} prompt  - User description
 * @param {string} platform - Target platform
 */
export async function generateFromText(
  prompt,
  company_email = null,
  company_phone = null,
  company_address = null,
  company_website = null,
  platform = "instagram"
) {
  const res = await fetch(`${API_BASE}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      prompt,
      platform,
      company_email,
      company_phone,
      company_address,
      company_website,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error: ${res.status}`);
  }
  return res.json();
}

/**
 * Generate ad from uploaded image
 * @param {File} file       - Image file
 * @param {string} platform - Target platform
 */
export async function generateFromImage(
  file,
  company_email = null,
  company_phone = null,
  company_address = null,
  company_website = null,
  platform = "instagram"
) {
  const form = new FormData();
  form.append("file", file);
  form.append("platform", platform);
  if (company_email) form.append("company_email", company_email);
  if (company_phone) form.append("company_phone", company_phone);
  if (company_address) form.append("company_address", company_address);
  if (company_website) form.append("company_website", company_website);

  const res = await fetch(`${API_BASE}/detect`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error: ${res.status}`);
  }
  return res.json();
}

export async function submitFeedback(generationId, payload) {
  const res = await fetch(`${API_BASE}/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      generation_id: generationId,
      ...payload,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error: ${res.status}`);
  }
  return res.json();
}

export async function fetchHistory(limit = 12) {
  const res = await fetch(`${API_BASE}/history?limit=${limit}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error: ${res.status}`);
  }
  return res.json();
}

export async function optimizePrompt(prompt, mode = "text") {
  const search = new URLSearchParams({ prompt, mode });
  const res = await fetch(`${API_BASE}/optimize-prompt?${search.toString()}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error: ${res.status}`);
  }
  return res.json();
}

/**
 * Resize an existing ad image for a specific platform
 * @param {string} imageUrl - Relative URL like /output/xxx.png
 * @param {string} platform - Target platform
 */
export async function resizeImage(imageUrl, platform) {
  const res = await fetch(`${API_BASE}/resize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ image_url: imageUrl, platform }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error: ${res.status}`);
  }
  return res.json();
}

/**
 * Build full image URL from relative path
 */
export function getImageUrl(relativePath) {
  if (!relativePath) return null;
  if (relativePath.startsWith("http")) return relativePath;
  return `${API_BASE}${relativePath}`;
}
