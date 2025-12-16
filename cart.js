/* 🌈 Animated Background */
const colors = [
    "linear-gradient(120deg, #89f7fe, #66a6ff)",
    "linear-gradient(120deg, #fbc2eb, #a6c1ee)",
    "linear-gradient(120deg, #fddb92, #d1fdff)",
    "linear-gradient(120deg, #84fab0, #8fd3f4)"
];

let index = 0;
setInterval(() => {
    document.body.style.background = colors[index];
    index = (index + 1) % colors.length;
}, 2500);

/* 🧾 Coupon Logic */
function applyCoupon() {
    const code = document.getElementById("couponCode").value.trim();
    const msg = document.getElementById("couponMsg");
    const amountEl = document.getElementById("finalAmount");

    let amount = parseFloat(amountEl.innerText);

    if (code === "SHOPLANE10") {
        const discount = amount * 0.1;
        amountEl.innerText = (amount - discount).toFixed(2);
        msg.innerText = "🎉 Coupon applied! 10% OFF";
        msg.style.color = "green";
    } 
    else {
        msg.innerText = "❌ Invalid coupon code";
        msg.style.color = "red";
    }
}
