/**
 * AirCast Global Navigation & User Profile Component
 * Provides modern navbar state, eco-green/sky-blue logo, user avatar, profile dropdown, and logout.
 */
document.addEventListener("DOMContentLoaded", () => {
    initAirCastNavbar();
});

async function initAirCastNavbar() {
    const navbar = document.querySelector(".navbar");
    if (!navbar) return;

    navbar.classList.add("modern-navbar");

    // Standardize Logo: "Air" in vibrant green, "Cast" in clear sky blue, with high-contrast icon box
    const logo = navbar.querySelector(".logo");
    if (logo) {
        logo.innerHTML = `
            <span class="logo-box">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>
                </svg>
            </span>
            <span class="logo-text"><span class="logo-air">Air</span><span class="logo-cast">Cast</span></span>
        `;
    }

    // Standardize Nav links
    let navLinks = navbar.querySelector(".nav-links") || navbar.querySelector("nav");
    if (navLinks) {
        navLinks.className = "nav-links";
        navLinks.innerHTML = `
            <a href="index.html" class="nav-item">Discover</a>
            <a href="dashboard.html" class="nav-item">My Trips</a>
            <a href="aqi.html" class="nav-item">Air Insights</a>
            <a href="planner.html" class="nav-item">Planner</a>
        `;

        const currentPath = window.location.pathname.toLowerCase();
        navLinks.querySelectorAll("a").forEach(link => {
            const href = link.getAttribute("href").toLowerCase();
            if (currentPath.endsWith(href) || (href === "index.html" && (currentPath.endsWith("/") || currentPath.endsWith("index.html")))) {
                link.classList.add("active");
            }
        });
    }

    // Locate or create nav-actions container
    let navActions = navbar.querySelector(".nav-actions");
    if (!navActions) {
        navActions = document.createElement("div");
        navActions.className = "nav-actions";
        navbar.appendChild(navActions);
    }

    const token = typeof AirCastAPI !== "undefined" ? AirCastAPI.getToken() : sessionStorage.getItem("aircast_token");

    if (!token) {
        navActions.innerHTML = `
            <a href="login.html" class="btn btn-sm btn-outline">Sign In</a>
            <a href="register.html" class="btn btn-sm btn-primary">Get Started</a>
        `;
        return;
    }

    try {
        let user = null;
        if (typeof AirCastAPI !== "undefined") {
            user = await AirCastAPI.getCurrentUser();
        } else {
            const res = await fetch("http://127.0.0.1:8000/api/auth/me", {
                headers: { "Authorization": `Bearer ${token}` }
            });
            if (res.ok) user = await res.json();
        }

        if (!user) throw new Error("No user returned");

        const initials = getInitials(user.full_name || user.email);
        const displayName = (user.full_name || user.email.split("@")[0]);

        // High-contrast profile button and accessible dropdown
        navActions.innerHTML = `
            <div class="user-profile-menu" id="userProfileMenu" style="position: relative; display: inline-flex; align-items: center;">
                <button type="button" class="user-avatar-btn" id="userAvatarBtn" aria-expanded="false" aria-label="User profile">
                    <div class="user-avatar-circle" title="${escapeHtml(displayName)}">
                        <span>${escapeHtml(initials)}</span>
                    </div>
                    <span class="user-nav-name">${escapeHtml(displayName)}</span>
                    <svg class="dropdown-chevron" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">
                        <polyline points="6 9 12 15 18 9"></polyline>
                    </svg>
                </button>

                <div class="user-profile-dropdown" id="userProfileDropdown">
                    <div class="dropdown-header">
                        <div class="dropdown-avatar-large">${escapeHtml(initials)}</div>
                        <div class="dropdown-user-details">
                            <strong class="dropdown-user-name">${escapeHtml(user.full_name || displayName)}</strong>
                            <span class="dropdown-user-email">${escapeHtml(user.email)}</span>
                            ${user.city ? `<span class="dropdown-user-city" style="font-size: 11px; color: #10b981; font-weight: 700; margin-top: 3px;">📍 ${escapeHtml(user.city)}</span>` : ""}
                        </div>
                    </div>

                    <a href="dashboard.html" class="dropdown-menu-item">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path></svg>
                        <span>My Trips</span>
                    </a>
                    <a href="planner.html" class="dropdown-menu-item">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"></polygon></svg>
                        <span>Plan New Trip</span>
                    </a>
                    <a href="aqi.html" class="dropdown-menu-item">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2"><path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"></path></svg>
                        <span>Air Insights</span>
                    </a>

                    <div class="dropdown-divider"></div>

                    <button type="button" class="dropdown-menu-item logout-action" id="dropdownLogoutBtn">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#dc2626" stroke-width="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>
                        <span>Sign Out</span>
                    </button>
                </div>
            </div>
        `;

        const avatarBtn = document.getElementById("userAvatarBtn");
        const dropdown = document.getElementById("userProfileDropdown");
        const logoutBtn = document.getElementById("dropdownLogoutBtn");

        function closeDropdown() {
            dropdown.classList.remove("show");
            dropdown.style.display = "none";
            avatarBtn.setAttribute("aria-expanded", "false");
        }

        function openDropdown() {
            dropdown.classList.add("show");
            dropdown.style.display = "flex";
            avatarBtn.setAttribute("aria-expanded", "true");
        }

        avatarBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            const isOpen = dropdown.classList.contains("show") || dropdown.style.display === "flex";
            if (isOpen) {
                closeDropdown();
            } else {
                openDropdown();
            }
        });

        document.addEventListener("click", (e) => {
            if (!dropdown.contains(e.target) && !avatarBtn.contains(e.target)) {
                closeDropdown();
            }
        });

        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape") {
                closeDropdown();
            }
        });

        logoutBtn.addEventListener("click", () => {
            if (typeof AirCastAPI !== "undefined") {
                AirCastAPI.logout();
            } else {
                sessionStorage.clear();
                window.location.href = "login.html";
            }
        });

    } catch (err) {
        console.warn("Could not load user profile in navbar:", err);
        navActions.innerHTML = `
            <a href="dashboard.html" class="btn btn-sm btn-outline">Dashboard</a>
            <button type="button" class="btn btn-sm btn-outline" id="fallbackLogout">Sign Out</button>
        `;
        document.getElementById("fallbackLogout")?.addEventListener("click", () => {
            if (typeof AirCastAPI !== "undefined") AirCastAPI.logout();
        });
    }
}

function getInitials(name) {
    if (!name) return "AC";
    const parts = name.trim().split(/\s+/);
    if (parts.length >= 2) {
        return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
    }
    return name.slice(0, 2).toUpperCase();
}

function escapeHtml(text) {
    if (!text) return "";
    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
