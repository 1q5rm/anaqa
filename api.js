const API_BASE = "https://YOUR-SERVER-DOMAIN";

// الرمز لا يُكتب في الملف: موقع GitHub Pages يقرؤه أي أحد
function getToken() {
  let token = localStorage.getItem("anaqa-api-token");
  if (!token) {
    token = (prompt("أدخل رمز المحرك") || "").trim();
    if (!token) throw new Error("لم يُدخل الرمز");
    localStorage.setItem("anaqa-api-token", token);
  }
  return token;
}

async function apiRequest(path, method = "GET") {
  const response = await fetch(API_BASE + path, {
    method,
    headers: { "Authorization": `Bearer ${getToken()}` },
    signal: AbortSignal.timeout(15000)
  });

  if (response.status === 401) localStorage.removeItem("anaqa-api-token");

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.detail || `Engine API error (${response.status})`);
  }

  return response.json();
}
