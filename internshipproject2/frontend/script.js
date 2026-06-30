const apiBase = window.location.origin;

function showLoader(show = true) {
  const loader = document.getElementById("loader");
  if (loader) {
    loader.classList.toggle("hidden", !show);
  }
}

function showNotification(message, type = "success") {
  const toast = document.getElementById("toast");
  if (!toast) return;
  toast.textContent = message;
  toast.className = `toast show ${type}`;
  clearTimeout(showNotification.timeout);
  showNotification.timeout = setTimeout(() => {
    toast.className = "toast";
  }, 2500);
}

async function uploadResume(event) {
  event?.preventDefault();
  const fileInput = document.getElementById("resumeFile");
  const resultBox = document.getElementById("uploadResult");
  if (!fileInput?.files?.length) {
    showNotification("Choose a resume file first", "error");
    return;
  }

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  showLoader(true);

  try {
    const response = await fetch("/upload", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();
    if (response.ok) {
      resultBox.innerHTML = `<strong>Uploaded successfully.</strong><br/>Candidate: ${data.candidate}`;
      showNotification(`Parsed ${data.candidate}`, "success");
      if (typeof fetchCandidates === "function") {
        fetchCandidates();
      }
    } else {
      resultBox.textContent = data.message || "Upload failed";
      showNotification(data.message || "Upload failed", "error");
    }
  } catch (error) {
    resultBox.textContent = "An unexpected error occurred";
    showNotification("Upload failed", "error");
  } finally {
    showLoader(false);
  }
}

async function fetchCandidates() {
  showLoader(true);
  try {
    const response = await fetch("/candidates");
    const candidates = await response.json();
    window.currentCandidates = candidates;
    renderCandidates(candidates);
  } catch (error) {
    showNotification("Unable to load candidates", "error");
  } finally {
    showLoader(false);
  }
}

function renderCandidates(candidates = window.currentCandidates || []) {
  const list = document.getElementById("candidateList");
  if (!list) return;

  if (!candidates.length) {
    list.innerHTML = "<p>No candidates found.</p>";
    return;
  }

  list.innerHTML = candidates
    .map(
      (candidate) => `
        <article class="candidate-item">
          <div>
            <strong>${candidate.name || "Unnamed Candidate"}</strong>
            <p>${candidate.email || "No email provided"}</p>
            <div>${(candidate.skills || []).slice(0, 4).map((skill) => `<span class="badge">${skill}</span>`).join("")}</div>
          </div>
          <div class="candidate-actions">
            <button class="btn primary" onclick="viewCandidate(${candidate.id})">View</button>
            <button class="btn" onclick="previewResume(${candidate.id})">Preview</button>
            <button class="btn" onclick="deleteCandidate(${candidate.id})">Delete</button>
          </div>
        </article>
      `
    )
    .join("");
}

async function viewCandidate(candidateId) {
  showLoader(true);
  try {
    const response = await fetch(`/candidate/${candidateId}`);
    const candidate = await response.json();
    const panel = document.getElementById("candidateDetails");
    if (panel) {
      panel.innerHTML = `
        <h4>${candidate.name || "Unnamed Candidate"}</h4>
        <p><strong>Email:</strong> ${candidate.email || "N/A"}</p>
        <p><strong>Phone:</strong> ${candidate.phone || "N/A"}</p>
        <p><strong>Address:</strong> ${candidate.address || "N/A"}</p>
        <p><strong>LinkedIn:</strong> ${candidate.linkedin || "N/A"}</p>
        <p><strong>GitHub:</strong> ${candidate.github || "N/A"}</p>
        <p><strong>Skills:</strong> ${(candidate.skills || []).join(", ")}</p>
        <p><strong>Education:</strong> ${(candidate.education || []).join(", ")}</p>
        <p><strong>Experience:</strong> ${(candidate.experience || []).join(", ")}</p>
        <p><strong>Projects:</strong> ${(candidate.projects || []).join(", ")}</p>
        <p><strong>Languages:</strong> ${(candidate.languages || []).join(", ")}</p>
        <p><strong>Certifications:</strong> ${(candidate.certifications || []).join(", ")}</p>
      `;
    }
  } catch (error) {
    showNotification("Unable to view candidate", "error");
  } finally {
    showLoader(false);
  }
}

async function deleteCandidate(candidateId) {
  if (!window.confirm("Delete this candidate?")) return;
  showLoader(true);
  try {
    const response = await fetch(`/candidate/${candidateId}`, { method: "DELETE" });
    const data = await response.json();
    if (response.ok) {
      showNotification(data.message || "Candidate removed", "success");
      fetchCandidates();
    } else {
      showNotification(data.message || "Delete failed", "error");
    }
  } catch (error) {
    showNotification("Delete failed", "error");
  } finally {
    showLoader(false);
  }
}

async function searchCandidate() {
  const term = document.getElementById("searchInput")?.value || "";
  showLoader(true);
  try {
    const response = await fetch(`/search?q=${encodeURIComponent(term)}`);
    const candidates = await response.json();
    window.currentCandidates = candidates;
    renderCandidates(candidates);
    showNotification(`Showing ${candidates.length} matches`, "success");
  } catch (error) {
    showNotification("Search failed", "error");
  } finally {
    showLoader(false);
  }
}

function searchCandidateFromHome() {
  const term = document.getElementById("homeSearch")?.value || "";
  sessionStorage.setItem("resumeSearch", term);
  window.location.href = "/results.html";
}

function previewResume(candidateId) {
  window.open(`/download/${candidateId}`, "_blank");
}

async function loadStats() {
  try {
    const response = await fetch("/stats");
    const stats = await response.json();
    document.getElementById("totalCandidates").textContent = stats.total_candidates || 0;
    document.getElementById("skillsCount").textContent = stats.skills_count || 0;
    document.getElementById("recentUploads").textContent = stats.recent_uploads || 0;
  } catch (error) {
    console.error("Stats unavailable", error);
  }
}

function initTheme() {
  const toggle = document.getElementById("themeToggle");
  toggle?.addEventListener("click", () => {
    document.body.classList.toggle("dark");
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  const uploadForm = document.getElementById("uploadForm");
  if (uploadForm) {
    uploadForm.addEventListener("submit", uploadResume);
  }

  const searchInput = document.getElementById("searchInput");
  if (searchInput) {
    const savedSearch = sessionStorage.getItem("resumeSearch") || "";
    searchInput.value = savedSearch;
    if (savedSearch) {
      searchCandidate();
    } else {
      fetchCandidates();
    }
  }

  if (document.getElementById("recentCandidates")) {
    fetch("/candidates")
      .then((response) => response.json())
      .then((candidates) => {
        const container = document.getElementById("recentCandidates");
        container.innerHTML = candidates.slice(0, 5).map((candidate) => `
          <article class="candidate-item">
            <div>
              <strong>${candidate.name || "Unnamed Candidate"}</strong>
              <p>${candidate.email || "No email"}</p>
            </div>
            <button class="btn primary" onclick="viewCandidate(${candidate.id})">Open</button>
          </article>
        `).join("");
      });
  }

  loadStats();
});

window.uploadResume = uploadResume;
window.fetchCandidates = fetchCandidates;
window.viewCandidate = viewCandidate;
window.deleteCandidate = deleteCandidate;
window.searchCandidate = searchCandidate;
window.showLoader = showLoader;
window.showNotification = showNotification;
window.previewResume = previewResume;
window.searchCandidateFromHome = searchCandidateFromHome;
