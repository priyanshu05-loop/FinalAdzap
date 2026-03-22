const API_BASE = "http://localhost:8000";

/**
 * Generate ad from text prompt
 * @param {string} prompt  - User description
 * @param {string} platform - Target platform
 */
export async function generateFromText(prompt, company_email = null, company_phone = null, platform = "instagram") {
  const res = await fetch(`${API_BASE}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt, platform, company_email, company_phone }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server error: ${res.status}`);
  }
  return res.json();
}

/**
 * Generate ad from uploaded image (YOLO + BLIP + Gemini pipeline)
 * @param {File} file       - Image file
 * @param {string} platform - Target platform
 */
export async function generateFromImage(file, platform = "instagram") {
  const form = new FormData();
  form.append("file", file);
  form.append("platform", platform);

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
