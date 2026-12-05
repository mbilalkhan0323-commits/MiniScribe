
const transcriptInput = document.getElementById("transcript");
const generateBtn = document.getElementById("generateBtn");
const errorMessage = document.getElementById("errorMessage");
const resultsSection = document.getElementById("results");

function clearTranscript() {
    // Transcript box clear karo
    transcriptInput.value = "";

    // Error message clear karo
    errorMessage.textContent = "";

    // Purane results hide karo
    resultsSection.classList.add("hidden");

    // Purane SOAP notes clear karo
    document.getElementById("subjective").textContent = "";
    document.getElementById("objective").textContent = "";
    document.getElementById("assessment").textContent = "";
    document.getElementById("plan").textContent = "";

    // Diagnoses clear karo
    document.getElementById("diagnoses").replaceChildren();

    // ICD-10 results clear karo
    document.getElementById("icdResults").replaceChildren();

    // Notice clear karo
    document.getElementById("notice").textContent = "";
}
async function generateNotes() {
    const transcript = transcriptInput.value.trim();

    errorMessage.textContent = "";
    resultsSection.classList.add("hidden");

    if (!transcript) {
        errorMessage.textContent = "Please enter a transcript first.";
        return;
    }

    generateBtn.disabled = true;
    generateBtn.textContent = "Generating...";

    try {
        const response = await fetch("http://127.0.0.1:8000/process", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ transcript })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                typeof data.detail === "string"
                    ? data.detail
                    : "Unable to process transcript. Please try again."
            );
        }

        displaySOAPNotes(data.soap_note);
        displayDiagnoses(data.soap_note.diagnoses);
        displayICDCandidates(data.icd10_candidates);

        document.getElementById("notice").textContent =
            data.notice || "Human review is required.";

        resultsSection.classList.remove("hidden");

        resultsSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {
        errorMessage.textContent =
            error.message || "Could not connect to MiniScribe backend.";

    } finally {
        generateBtn.disabled = false;
        generateBtn.textContent = "Generate SOAP Notes →";
    }
}

function displaySOAPNotes(note) {
    document.getElementById("subjective").textContent =
        note.subjective || "Not provided";

    document.getElementById("objective").textContent =
        note.objective || "Not provided";

    document.getElementById("assessment").textContent =
        note.assessment || "Not provided";

    document.getElementById("plan").textContent =
        note.plan || "Not provided";
}

function displayDiagnoses(diagnoses) {
    const container = document.getElementById("diagnoses");
    container.replaceChildren();

    if (!diagnoses || diagnoses.length === 0) {
        container.textContent = "No explicit diagnosis provided.";
        return;
    }

    diagnoses.forEach(diagnosis => {
        const tag = document.createElement("span");
        tag.className = "diagnosis-tag";
        tag.textContent = diagnosis;
        container.appendChild(tag);
    });
}

function displayICDCandidates(candidates) {
    const container = document.getElementById("icdResults");
    container.replaceChildren();

    if (!candidates || Object.keys(candidates).length === 0) {
        container.textContent = "No ICD-10 candidates found.";
        return;
    }

    for (const [diagnosis, results] of Object.entries(candidates)) {
        const heading = document.createElement("h3");
        heading.textContent = "Results for: " + diagnosis;
        heading.style.margin = "20px 0 12px";
        container.appendChild(heading);

        if (!results || results.length === 0) {
            const empty = document.createElement("p");
            empty.textContent = "No matching candidates found.";
            container.appendChild(empty);
            continue;
        }

        results.forEach(result => {
            const card = document.createElement("article");
            card.className = "icd-card";

            const code = document.createElement("span");
            code.className = "icd-code";
            code.textContent = result.code;

            const description = document.createElement("h3");
            description.textContent = result.description;

            const source = document.createElement("p");
            source.textContent =
                "Source: " + result.code_source +
                " | Source line: " + result.source_line;

            card.append(code, description, source);
            container.appendChild(card);
        });
    }
}
