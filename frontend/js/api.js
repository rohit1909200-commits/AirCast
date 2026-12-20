const API_BASE_URL = (() => {
    const hostname = window.location.hostname;

    const isLocal =
        hostname === "localhost" ||
        hostname === "127.0.0.1";

    if (isLocal) {
        return `http://${hostname}:8000/api`;
    }

    return "https://YOUR-RENDER-SERVICE.onrender.com/api";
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

    getCachedUser() {
        const cached = sessionStorage.getItem("aircast_user");
        if (!cached) return null;
        try {
            return JSON.parse(cached);
        } catch (_) {
            return null;
        }
    },

    getSavedTripsKey(user = null) {
        const resolvedUser = user || this.getCachedUser();
        if (resolvedUser && resolvedUser.id !== undefined && resolvedUser.id !== null) {
            return `aircast_saved_trips_user_${resolvedUser.id}`;
        }
        return "aircast_saved_trips_guest";
    },

    getSavedTrips(user = null) {
        const resolvedUser = user || this.getCachedUser();
        const key = this.getSavedTripsKey(resolvedUser);
        try {
            const parsed = JSON.parse(localStorage.getItem(key) || "[]");
            if (!Array.isArray(parsed)) return [];
            if (resolvedUser && resolvedUser.id !== undefined && resolvedUser.id !== null) {
                return parsed.filter(
                    t => t && (t.user_id === undefined || t.user_id === null || String(t.user_id) === String(resolvedUser.id))
                );
            }
            return parsed;
        } catch (_) {
            return [];
        }
    },

    setSavedTrips(trips, user = null) {
        const key = this.getSavedTripsKey(user);
        try {
            localStorage.setItem(key, JSON.stringify(Array.isArray(trips) ? trips : []));
            // Clear legacy shared unscoped key so trips can never leak between accounts
            localStorage.removeItem("aircast_saved_trips");
        } catch (_) {}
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
