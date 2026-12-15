document.addEventListener("DOMContentLoaded", () => {
    // 1. Block past dates in the booking date picker
    const dateInput = document.getElementById("bookingDate");
    if (dateInput) {
        const today = new Date().toISOString().split("T")[0];
        dateInput.setAttribute("min", today);
        dateInput.value = today; // Default to today
    }

    // 2. Close booking modal when clicking outside the white modal box
    const modal = document.getElementById("bookingModal");
    if (modal) {
        modal.addEventListener("click", (event) => {
            if (event.target === modal) {
                closeBookingModal();
            }
        });
    }

    // 3. Live search as the user types (no need to click Search button every time)
    const searchInput = document.getElementById("searchInput");
    const categoryFilter = document.getElementById("categoryFilter");
    const locationFilter = document.getElementById("locationFilter");

    if (searchInput && categoryFilter && locationFilter) {
        searchInput.addEventListener("input", filterServices);
        categoryFilter.addEventListener("change", filterServices);
        locationFilter.addEventListener("change", filterServices);
    }
});

// --- Booking Modal Functions (index.html) ---
function openBookingModal(serviceId, serviceTitle, providerName) {
    const idField = document.getElementById("modalServiceId");
    const infoText = document.getElementById("modalServiceInfo");
    const modal = document.getElementById("bookingModal");

    if (idField && infoText && modal) {
        idField.value = serviceId;
        infoText.innerText = `${serviceTitle} — ${providerName}`;
        modal.classList.add("active");
    }
}

function closeBookingModal() {
    const modal = document.getElementById("bookingModal");
    if (modal) {
        modal.classList.remove("active");
    }
}

// --- Live Search & Category/Location Filter (index.html) ---
function filterServices(event) {
    if (event) event.preventDefault();

    const searchInput = document.getElementById("searchInput");
    const categoryFilter = document.getElementById("categoryFilter");
    const locationFilter = document.getElementById("locationFilter");
    const resultCount = document.getElementById("resultCount");

    if (!searchInput || !categoryFilter || !locationFilter) return;

    const query = searchInput.value.toLowerCase().trim();
    const category = categoryFilter.value;
    const location = locationFilter.value;

    const cards = document.querySelectorAll("#serviceGrid .card");
    let visibleCount = 0;

    cards.forEach((card) => {
        const text = card.innerText.toLowerCase();
        const cardCat = card.getAttribute("data-category");
        const cardLoc = card.getAttribute("data-location");

        const matchesQuery = text.includes(query);
        const matchesCat = category === "all" || cardCat === category;
        const matchesLoc = location === "all" || cardLoc === location;

        if (matchesQuery && matchesCat && matchesLoc) {
            card.style.display = "flex";
            visibleCount++;
        } else {
            card.style.display = "none";
        }
    });

    if (resultCount) {
        resultCount.innerText = `Showing ${visibleCount} service(s)`;
    }
}

// --- Login / Register Tab Switcher (login.html) ---
function switchAuth(mode) {
    const isLogin = mode === "login";
    const loginForm = document.getElementById("loginForm");
    const registerForm = document.getElementById("registerForm");
    const loginTab = document.getElementById("loginTab");
    const registerTab = document.getElementById("registerTab");

    if (loginForm && registerForm) {
        loginForm.style.display = isLogin ? "block" : "none";
        registerForm.style.display = isLogin ? "none" : "block";
        loginTab.classList.toggle("active", isLogin);
        registerTab.classList.toggle("active", !isLogin);
    }
}

function toggleProviderFields() {
    const roleSelect = document.getElementById("roleSelect");
    const providerFields = document.getElementById("providerFields");

    if (roleSelect && providerFields) {
        providerFields.style.display = roleSelect.value === "provider" ? "block" : "none";
    }
}

// --- Provider Status Update Confirmation (provider.html) ---
function confirmStatusChange(actionName) {
    return confirm(`Are you sure you want to mark this booking as "${actionName}"?`);
}