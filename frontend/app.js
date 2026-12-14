const uploadForm = document.getElementById("uploadForm");
const pdfInput = document.getElementById("pdfInput");
const fileNameLabel = document.getElementById("fileNameLabel");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");

const docList = document.getElementById("docList");
const chunkStats = document.getElementById("chunkStats");
const clearBtn = document.getElementById("clearBtn");
const sourceFilter = document.getElementById("sourceFilter");

const askForm = document.getElementById("askForm");
const questionInput = document.getElementById("questionInput");
const askBtn = document.getElementById("askBtn");
const answerCard = document.getElementById("answerCard");
const answerBody = document.getElementById("answerBody");
const citationsGrid = document.getElementById("citationsGrid");
const latencyBadge = document.getElementById("latencyBadge");

pdfInput.addEventListener("change", () => {
  fileNameLabel.textContent = pdfInput.files[0]
    ? pdfInput.files[0].name
    : "Choose a PDF file...";
});

async function refreshDocuments() {
  try {
    const res = await fetch("/api/documents");
    const data = await res.json();

    chunkStats.textContent = `${data.total_chunks} chunks indexed across ${data.documents.length} file(s)`;
    docList.innerHTML = "";
    sourceFilter.innerHTML = '<option value="">All Indexed Documents</option>';

    data.documents.forEach((docName) => {
      const li = document.createElement("li");
      li.textContent = docName;
      docList.appendChild(li);

      const opt = document.createElement("option");
      opt.value = docName;
      opt.textContent = docName;
      sourceFilter.appendChild(opt);
    });
  } catch (err) {
    console.error("Failed to load documents:", err);
  }
}

uploadForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!pdfInput.files[0]) return;

  const formData = new FormData();
  formData.append("file", pdfInput.files[0]);

  uploadBtn.disabled = true;
  uploadBtn.textContent = "Indexing PDF...";
  uploadStatus.className = "status-msg";
  uploadStatus.textContent = "Extracting text and generating embeddings...";

  try {
    const res = await fetch("/api/upload", { method: "POST", body: formData });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Upload failed");

    uploadStatus.className = "status-msg ok";
    uploadStatus.textContent = `${data.filename}: ${data.message}`;
    uploadForm.reset();
    fileNameLabel.textContent = "Choose a PDF file...";
    await refreshDocuments();
  } catch (err) {
    uploadStatus.className = "status-msg err";
    uploadStatus.textContent = err.message;
  } finally {
    uploadBtn.disabled = false;
    uploadBtn.textContent = "Index Document";
  }
});

askForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = questionInput.value.trim();
  if (!question) return;

  askBtn.disabled = true;
  askBtn.textContent = "Searching & Generating...";
  const t0 = performance.now();

  try {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        top_k: 4,
        source_filter: sourceFilter.value || null,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Query failed");

    const elapsedSec = ((performance.now() - t0) / 1000).toFixed(2);
    latencyBadge.textContent = `${elapsedSec}s`;
    answerBody.textContent = data.answer;

    citationsGrid.innerHTML = "";
    data.citations.forEach((c) => {
      const card = document.createElement("div");
      card.className = "citation-card";
      card.innerHTML = `
        <div class="citation-meta">${c.source} — Page ${c.page}</div>
        <div class="citation-snippet">"${c.snippet}"</div>
      `;
      citationsGrid.appendChild(card);
    });

    answerCard.classList.remove("hidden");
  } catch (err) {
    alert(err.message);
  } finally {
    askBtn.disabled = false;
    askBtn.textContent = "Ask Question";
  }
});

clearBtn.addEventListener("click", async () => {
  if (!confirm("Remove all indexed documents from ChromaDB?")) return;
  await fetch("/api/documents", { method: "DELETE" });
  answerCard.classList.add("hidden");
  await refreshDocuments();
});

refreshDocuments();