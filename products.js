document.addEventListener("DOMContentLoaded", () => {

    /* ======================
       Search Filter
    ===================== */
    const searchInput = document.getElementById("searchInput");
    searchInput?.addEventListener("keyup", () => {
        const value = searchInput.value.toLowerCase();
        document.querySelectorAll(".product-card").forEach(card => {
            card.style.display = card.dataset.name.toLowerCase().includes(value) ? "block" : "none";
        });
    });

    /* ======================
       Dark Mode Toggle
    ===================== */
    const darkBtn = document.getElementById("darkToggle");
    darkBtn?.addEventListener("click", () => {
        document.documentElement.classList.toggle("dark");
        darkBtn.textContent = document.documentElement.classList.contains("dark") ? "☀️" : "🌙";
    });

    /* ======================
       Remove Skeletons on Load
    ===================== */
    document.querySelectorAll(".skeleton-card").forEach(s => s.remove());

    /* ======================
       Hero Banner Carousel (2 sec)
    ===================== */
    const heroImages = document.querySelectorAll(".hero-img");
    let heroIndex = 0;
    if (heroImages.length > 0) {
        heroImages[0].classList.add("active"); // Show first image initially
        setInterval(() => {
            heroImages[heroIndex].classList.remove("active");
            heroIndex = (heroIndex + 1) % heroImages.length;
            heroImages[heroIndex].classList.add("active");
        }, 2000); // 2000ms = 2 seconds
    }

    /* ======================
       Background Color Rotation (2-3 sec)
    ===================== */
    const bgColors = ["#f8fafc", "#fff5f7", "#f0f9ff", "#fffaf0", "#f4fff8"];
    let bgIndex = 0;
    setInterval(() => {
        if (!document.documentElement.classList.contains("dark")) {
            document.body.style.backgroundColor = bgColors[bgIndex];
            bgIndex = (bgIndex + 1) % bgColors.length;
        }
    }, 2500); // 2500ms = 2.5 seconds

    /* ======================
       Toast Notifications + Undo
    ===================== */
    const toast = document.getElementById("toast");
    const toastMsg = document.getElementById("toastMsg");
    const undoBtn = document.getElementById("undoBtn");
    const toastSound = document.getElementById("toastSound");
    const cartBadge = document.querySelector(".cart-badge");

    let undoAction = null;
    let cartCount = parseInt(cartBadge?.textContent || 0);

    function showToast(message, type = "success", undo = null) {
        if (!toast) return;
        toastMsg.textContent = message;
        toast.className = `toast show ${type}`;
        undoAction = undo;
        undoBtn.style.display = undo ? "inline-block" : "none";

        if (toastSound) {
            toastSound.currentTime = 0;
            toastSound.play();
        }

        setTimeout(() => {
            toast.classList.remove("show");
        }, 3000);
    }

    undoBtn?.addEventListener("click", () => {
        if (undoAction) undoAction();
        toast.classList.remove("show");
    });

    /* ======================
       Add to Cart (Live Badge + Undo)
    ===================== */
    document.querySelectorAll(".btn").forEach(btn => {
        btn.addEventListener("click", e => {
            e.preventDefault();
            cartCount++;
            if (cartBadge) {
                cartBadge.textContent = cartCount;
                cartBadge.style.animation = "pop 0.3s ease";
            }
            showToast("🛒 Added to cart", "success", () => {
                cartCount = Math.max(cartCount - 1, 0);
                if (cartBadge) cartBadge.textContent = cartCount;
            });
            setTimeout(() => {
                window.location.href = btn.href;
            }, 400);
        });
    });

    /* ======================
       Wishlist Toggle + Toast + Undo
    ===================== */
    window.toggleWishlist = function(el) {
        if (!el) return;
        el.classList.toggle("active");
        const added = el.classList.contains("active");
        el.textContent = added ? "❤️" : "♡";
        showToast(
            added ? "❤️ Added to wishlist" : "❌ Removed from wishlist",
            "wishlist",
            () => {
                el.classList.toggle("active");
                el.textContent = el.classList.contains("active") ? "❤️" : "♡";
            }
        );
    };

});
