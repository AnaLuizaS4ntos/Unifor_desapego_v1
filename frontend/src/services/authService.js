import api from "./api";

const USER_STORAGE_KEY = "unifor_user";

export function getStoredUser() {
    try {
        const saved = localStorage.getItem(USER_STORAGE_KEY);
        return saved ? JSON.parse(saved) : null;
    } catch {
        return null;
    }
}

export function setStoredUser(user) {
    try {
        if (user) {
            localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(user));
        } else {
            localStorage.removeItem(USER_STORAGE_KEY);
        }
    } catch (e) {
        console.error("Erro ao salvar usuário no storage:", e);
    }
}

export function clearStoredUser() {
    try {
        localStorage.removeItem(USER_STORAGE_KEY);
    } catch (e) {
        console.error("Erro ao limpar usuário do storage:", e);
    }
}

export async function login(email, password) {
    const response = await api.post("/auth/login", {
        email,
        password
    });
    if (response.data?.usuario) {
        setStoredUser(response.data.usuario);
    }
    return response.data;
}

export async function register(userData) {
    const response = await api.post("/auth/register", userData);
    if (response.data?.usuario) {
        setStoredUser(response.data.usuario);
    }
    return response.data;
}
