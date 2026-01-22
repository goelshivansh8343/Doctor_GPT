const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");

function addMessage(text, sender) {
    const div = document.createElement("div");
    div.classList.add("message", sender);
    div.textContent = text;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
    const msg = userInput.value.trim();
    if (!msg) return;

    addMessage(msg, "user");
    userInput.value = "";

    addMessage("DoctorGPT is typing...", "typing");

    try {
        const response = await fetch("http://localhost:8000/Text_Bot", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: msg })
        });

        const data = await response.json();

        chatBox.removeChild(chatBox.lastChild); // remove typing...

        addMessage(data.response, "ai");

    } catch (error) {
        chatBox.removeChild(chatBox.lastChild);
        addMessage("❌ Error connecting to server.", "ai");
    }
}

userInput.addEventListener("keypress", e => {
    if (e.key === "Enter") sendMessage();
});
