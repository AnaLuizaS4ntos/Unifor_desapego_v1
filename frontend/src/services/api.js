// Cliente de API HTTP usando a Fetch API nativa do navegador
// 100% compatível com a interface do axios (api.get, api.post, api.delete),
// mas com zero dependências externas e performance máxima.

const rawUrl = (import.meta.env.VITE_API_URL || "https://uni-desapego-d2od.onrender.com").trim().replace(/\/$/, "");
const BASE_URL = rawUrl.endsWith("/api") ? rawUrl : `${rawUrl}/api`;

async function request(endpoint, options = {}) {
    const cleanEndpoint = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;
    const url = `${BASE_URL}${cleanEndpoint}`;

    const headers = {
        "Content-Type": "application/json",
        ...(options.headers || {})
    };

    const res = await fetch(url, {
        ...options,
        headers
    });

    let data;
    try {
        data = await res.json();
    } catch {
        data = null;
    }

    if (!res.ok) {
        const error = new Error(data?.erro || data?.error || `Erro HTTP ${res.status}`);
        error.response = { data, status: res.status };
        throw error;
    }

    return { data, status: res.status };
}

const api = {
    get: (endpoint, options) => request(endpoint, { ...options, method: "GET" }),
    post: (endpoint, body, options) => request(endpoint, { ...options, method: "POST", body: JSON.stringify(body) }),
    put: (endpoint, body, options) => request(endpoint, { ...options, method: "PUT", body: JSON.stringify(body) }),
    delete: (endpoint, options) => request(endpoint, { ...options, method: "DELETE" }),
};

export default api;
