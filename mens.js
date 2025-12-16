/* ===== Search ===== */
const searchInput = document.getElementById("searchInput");
searchInput.addEventListener("keyup", () => {
    const value = searchInput.value.toLowerCase();
    document.querySelectorAll(".mens-card").forEach(card => {
        card.style.display = card.dataset.name.includes(value)
            ? "block"
            : "none";
    });
});

/* ===== Toast ===== */
const toast = document.getElementById("toast");
const toastMsg = document.getElementById("toastMsg");

function showToast(msg) {
    toastMsg.textContent = msg;
    toast.classList.add("show");

    setTimeout(() => {
        toast.classList.remove("show");
    }, 3000);
}

function addToCart() {
    showToast("Added to cart 🛒");
}

/* ===== Wishlist ===== */
function addWishlist(el) {
    el.textContent = "❤️";
    showToast("Added to wishlist ❤️");
}
