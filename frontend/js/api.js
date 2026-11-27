
const API_BASE_URL = (() => {
    const host = (typeof window !== "undefined" && window.location && window.location.hostname)
        ? window.location.hostname
        : "127.0.0.1";
    return `http://${host}:8000/api`;
})();

const AirCastAPI = {
    getToken() {
        return sessionStorage.getItem("aircast_token");
    },

    setToken(token) {
        sessionStorage.setItem("aircast_token", token);
    },

    clearToken() {
        sessionStorage.removeItem("aircast_token");
        sessionStorage.removeItem("aircast_user");
    },

    async request(endpoint, options = {}) {
        const headers = {
            "Content-Type": "application/json",
            ...options.headers
        };

        const token = this.getToken();

        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }

        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers
        });

        const contentType = response.headers.get("content-type") || "";

        const data = contentType.includes("application/json")
            ? await response.json()
            : await response.text();

        if (!response.ok) {
            const message =
                typeof data === "object"
                    ? data.detail || "Something went wrong."
                    : data || "Something went wrong.";

            throw new Error(
                Array.isArray(message)
                    ? message.map(item => item.msg).join(", ")
                    : message
            );
        }

        return data;
    },

    register(userData) {
        return this.request("/auth/register", {
            method: "POST",
            body: JSON.stringify(userData)
        });
    },

    async login(credentials) {
        const data = await this.request("/auth/login", {
            method: "POST",
            body: JSON.stringify(credentials)
        });

        this.setToken(data.access_token);
        try {
            await this.getCurrentUser(true);
        } catch (_) {}

        return data;
    },

    async getCurrentUser(forceRefresh = false) {
        if (!forceRefresh) {
            const cached = sessionStorage.getItem("aircast_user");
            if (cached) {
                try {
                    return JSON.parse(cached);
                } catch (_) {}
            }
        }
        const user = await this.request("/auth/me");
        sessionStorage.setItem("aircast_user", JSON.stringify(user));
        return user;
    },

    logout() {
        this.clearToken();
        window.location.href = "login.html";
    }
};

console.log("AirCast API helper loaded.");
