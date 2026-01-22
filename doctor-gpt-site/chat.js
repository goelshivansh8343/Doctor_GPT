const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");

function addMessage(text, sender) {
    const div = document.createElement("div");
    div.classList.add("message");
    div.classList.add(sender);
    div.textContent = text;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
    const msg = userInput.value.trim();
    if (!msg) return;

    addMessage(msg, "user");
    userInput.value = "";

    addMessage("DoctorGPT is typing...", "ai");
    
    try {
        const response = await fetch("http://localhost:8000/Emergency_Bot", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ query: msg })
        });

        const data = await response.json();

        // remove typing
        chatBox.removeChild(chatBox.lastChild);

        addMessage(data.response, "ai");
    } catch (error) {
        chatBox.removeChild(chatBox.lastChild);
        addMessage("❌ Server Error", "ai");
    }
}

userInput.addEventListener("keypress", e => {
    if (e.key === "Enter") sendMessage();
});
