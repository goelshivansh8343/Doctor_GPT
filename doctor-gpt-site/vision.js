// -------------------- IMAGE UPLOAD PREVIEW --------------------
const imgInput = document.getElementById("imageInput");
const preview = document.getElementById("preview-img");

imgInput.addEventListener("change", () => {
    const file = imgInput.files[0];
    preview.src = URL.createObjectURL(file);
    preview.style.display = "block";
});

// -------------------- VOICE RECORDING (CALL BACKEND) --------------------
const recordBtn = document.getElementById("recordBtn");

recordBtn.addEventListener("click", async () => {
    recordBtn.textContent = "🔴 Recording...";
    recordBtn.disabled = true;

   
        const res = await fetch("http://127.0.0.1:8000/Vision_Bot/Record", {
            method: "POST"
        });

        const data = await res.json();
        alert(data.message);

    
    recordBtn.textContent = "🎙 Record Voice";
    recordBtn.disabled = false;
});

// -------------------- SEND IMAGE TO BACKEND --------------------
async function sendVisionRequest() {
    const formData = new FormData();

    if (imgInput.files.length === 0) {
        alert("Please upload an image first!");
        return;
    }

    formData.append("image", imgInput.files[0]);

    const res = await fetch("http://127.0.0.1:8000/Vision_Bot/Image", {
        method: "POST",
        body: formData
    });

    const data = await res.json();

    alert("Response: " + data.answer);
}
