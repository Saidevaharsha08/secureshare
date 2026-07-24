// ===============================
// 🔔 UPDATE BADGE
// ===============================
function updateBadge() {
    fetch('/notify')
    .then(res => res.json())
    .then(data => {
        let badge = document.getElementById("badge");
        if (badge) {
            badge.innerText = data.count;
            badge.style.display = data.count > 0 ? "block" : "none";
        }
    })
    .catch(err => console.log("Error:", err));
}

// ===============================
// 🔔 NOTIFICATION CLICK
// ===============================
function checkNotifications() {
    fetch('/notify')
    .then(res => res.json())
    .then(data => {
        if (data.count === 0) {
            alert("No new files 📭");
        } else {
            alert("You have " + data.count + " new file(s) 📥");
        }
    })
    .catch(err => console.log("Error:", err));
}

// ===============================
// 🔔 NEW FILE ALERT
// ===============================
let lastCount = 0;

function checkNewFiles() {
    fetch('/notify')
    .then(res => res.json())
    .then(data => {
        if (data.count > lastCount) {
            alert("📥 New file received!");
        }
        lastCount = data.count;
    })
    .catch(err => console.log("Error:", err));
}

// ===============================
// 🚀 INITIALIZE
// ===============================
setInterval(() => {
    updateBadge();
    checkNewFiles();
}, 2000);

// Initial load
updateBadge();
