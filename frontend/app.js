async function generateTemplate() {
    const title = document.getElementById("projectTitle").value;
    const topic = document.getElementById("mainTopic").value;
    const docType = document.getElementById("docType").value;
    const slideCount = document.getElementById("slideCount").value;

    document.getElementById("spinner1").classList.remove("hidden");

    const response = await fetch("http://127.0.0.1:8000/generate-outline", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            title,
            topic,
            doc_type: docType,
            slide_count: Number(slideCount)
        })
    });

    const data = await response.json();

    document.getElementById("spinner1").classList.add("hidden");

    const slideList = document.getElementById("slideList");
    slideList.innerHTML = "";

    data.outline.split("\n").forEach(line => {
        if (line.trim() !== "") {
            slideList.innerHTML += `
                <input class="text-input w-full" value="${line.replace(/^\d+\.\s*/, '')}">
            `;
        }
    });

    document.getElementById("step1").classList.add("hidden");
    document.getElementById("step2").classList.remove("hidden");
}

function generateContent() {
    document.getElementById("spinner2").classList.remove("hidden");

    const title = document.getElementById("projectTitle").value;
    const slideInputs = document.querySelectorAll(".slide-input");
    const slides = Array.from(slideInputs).map(input => input.value);

    fetch("http://127.0.0.1:8000/generate-content", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                title,
                slides
            })
        })
        .then(res => res.json())
        .then(data => {
            document.getElementById("spinner2").classList.add("hidden");

            document.getElementById("messageArea").innerHTML = `
            <div class="p-4 mt-4 bg-green-100 text-green-800 rounded-lg">
                Final content generated successfully! Scroll down to download.
            </div>
            <div class="mt-4 p-4 bg-white rounded-xl shadow whitespace-pre-wrap">
                <pre class="whitespace-pre-wrap">${data.content}</pre>
            </div>
        `;

            // Show download buttons
            const downloadSection = document.getElementById("downloadSection");
            downloadSection.classList.remove("hidden");

            // Attach button events
            const contentList = data.content.split("\n\n");

            document.getElementById("downloadDocBtn").onclick = () =>
                exportFile("docx", contentList, title);

            document.getElementById("downloadPptBtn").onclick = () =>
                exportFile("pptx", contentList, title);
        });
}

function exportFile(fileType, content, title) {
    const exportType = fileType === "pptx" ? "ppt" : "doc";

    fetch("http://127.0.0.1:8000/export", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                title: title,
                content: content,
                export_type: exportType
            })
        })
        .then(async response => {
            if (!response.ok) {
                console.log("ERROR", await response.text());
                return;
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);

            const a = document.createElement("a");
            a.href = url;
            a.download = `${title}.${fileType}`;
            document.body.appendChild(a);
            a.click();
            a.remove();
        });
}