document.addEventListener("DOMContentLoaded", function() {
    const payBtn = document.getElementById("payBtn");

    payBtn.addEventListener("click", function(e) {
        // Basic validation
        const name = document.getElementById("name").value.trim();
        const email = document.getElementById("email").value.trim();
        const phone = document.getElementById("phone").value.trim();
        const address = document.getElementById("address").value.trim();

        if(!name || !email || !phone || !address){
            alert("Please fill all the fields before proceeding!");
            return;
        }

        const amount = parseFloat(document.getElementById("totalAmount").innerText) * 100; // in paise

        const options = {
            "key": "YOUR_RAZORPAY_KEY", // Replace with your Razorpay Test Key
            "amount": amount,
            "currency": "INR",
            "name": "Shoplane",
            "description": "Test Transaction",
            "handler": function (response){
                document.getElementById("paymentMsg").innerText = "✅ Payment Successful! Payment ID: " + response.razorpay_payment_id;
            },
            "prefill": {
                "name": name,
                "email": email,
                "contact": phone
            },
            "theme": {
                "color": "#0d6efd"
            }
        };

        const rzp = new Razorpay(options);
        rzp.open();
    });
});