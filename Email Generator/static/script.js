document.addEventListener("DOMContentLoaded", () => {
    const generateForm = document.getElementById("generate-form");
    const generateBtn = document.getElementById("generate-btn");
    const loadingSpinner = document.getElementById("loading-spinner");
    const outputContainer = document.getElementById("output-container");
    const generatedTextElem = document.getElementById("generated-text");
    const placeholder = document.getElementById("placeholder");

    const copyBtn = document.getElementById("copy-btn");
    const downloadTxtBtn = document.getElementById("download-txt-btn");
    const downloadPdfBtn = document.getElementById("download-pdf-btn");

    const embedBtn = document.getElementById("embed-btn");
    const uploadForm = document.getElementById("upload-form");
    const fileInput = document.getElementById("file");
    const generateDocsBtn = document.getElementById("generate-docs-btn");

    // --- Tabbed Interface --- //
    window.openTab = (evt, tabName) => {
        const tabContents = document.querySelectorAll(".tab-content");
        tabContents.forEach(tab => tab.classList.remove("active"));

        const tabLinks = document.querySelectorAll(".tab-link");
        tabLinks.forEach(link => link.classList.remove("active"));

        document.getElementById(tabName).classList.add("active");
        evt.currentTarget.classList.add("active");
    };

    // --- Form Submission --- //
    generateForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        placeholder.classList.add("hidden");
        outputContainer.classList.add("hidden");
        loadingSpinner.classList.remove("hidden");
        generateBtn.disabled = true;
        generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';

        const formData = new FormData(generateForm);
        const data = Object.fromEntries(formData.entries());

        try {
            const response = await fetch("/generate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(data),
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || `HTTP error! status: ${response.status}`);
            }

            generatedTextElem.textContent = result.generated_text;
            outputContainer.classList.remove("hidden");
            // Add a flip animation
            outputContainer.classList.add('flipped');
            setTimeout(() => outputContainer.classList.remove('flipped'), 500);

        } catch (error) {
            console.error("Error:", error);
            Swal.fire({
                icon: 'error',
                title: 'Oops...',
                text: `An error occurred: ${error.message}`,
            });
            placeholder.classList.remove("hidden"); // Show placeholder again on error
        } finally {
            loadingSpinner.classList.add("hidden");
            generateBtn.disabled = false;
            generateBtn.innerHTML = '<i class="fas fa-paper-plane"></i> Generate';
        }
    });

    // --- Output Actions --- //
    copyBtn.addEventListener("click", () => {
        navigator.clipboard.writeText(generatedTextElem.textContent)
            .then(() => 
                Swal.fire({
                    toast: true,
                    position: 'top-end',
                    icon: 'success',
                    title: 'Copied to clipboard!',
                    showConfirmButton: false,
                    timer: 2000,
                    timerProgressBar: true
                })
            )
            .catch(err => console.error("Failed to copy:", err));
    });

    downloadTxtBtn.addEventListener("click", () => {
        const blob = new Blob([generatedTextElem.textContent], { type: "text/plain" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "generated_report.txt";
        a.click();
        URL.revokeObjectURL(url);
    });

    downloadPdfBtn.addEventListener("click", () => {
        const { jsPDF } = window.jspdf;
        const doc = new jsPDF();
        doc.text(generatedTextElem.textContent, 10, 10);
        doc.save("generated_report.pdf");
    });

    // --- Knowledge Base Actions --- //
    if (embedBtn) {
        embedBtn.addEventListener("click", async () => {
            Swal.fire({
                title: 'Are you sure?',
                text: "This will re-embed all documents in the knowledge_base folder. This might take a while.",
                icon: 'warning',
                showCancelButton: true,
                confirmButtonColor: '#3085d6',
                cancelButtonColor: '#d33',
                confirmButtonText: 'Yes, embed them!'
            }).then(async (result) => {
                if (result.isConfirmed) {
                    showKnowledgeBaseSpinner(true);
                    try {
                        const response = await fetch("/embed", { method: "POST" });
                        const result = await response.json();
                        Swal.fire(
                            'Success!',
                            result.message || "Documents embedded successfully!",
                            'success'
                        );
                    } catch (error) {
                        Swal.fire(
                            'Error!',
                            `Error embedding documents: ${error.message}`,
                            'error'
                        );
                    } finally {
                        showKnowledgeBaseSpinner(false);
                    }
                }
            });
        });
    }

    // --- Drag and Drop File Upload --- //
    if (uploadForm) {
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            uploadForm.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        uploadForm.addEventListener('dragenter', () => uploadForm.classList.add('dragover'));
        uploadForm.addEventListener('dragleave', () => uploadForm.classList.remove('dragover'));
        uploadForm.addEventListener('drop', handleDrop, false);
        uploadForm.addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', handleFileSelect, false);

        function handleDrop(e) {
            uploadForm.classList.remove('dragover');
            const dt = e.dataTransfer;
            const files = dt.files;
            handleFiles(files);
        }
        
        function handleFileSelect(e) {
            const files = e.target.files;
            handleFiles(files);
        }

        async function handleFiles(files) {
            if (files.length === 0) return;
            const formData = new FormData();
            for (const file of files) {
                formData.append("file", file);
            }

            showKnowledgeBaseSpinner(true);
            try {
                const response = await fetch("/upload", {
                    method: "POST",
                    body: formData,
                });
                const result = await response.json();
                Swal.fire({
                    icon: 'success',
                    title: 'Success',
                    text: result.message || "File(s) uploaded successfully!",
                });
            } catch (error) {
                Swal.fire({
                    icon: 'error',
                    title: 'Oops...',
                    text: `Error uploading file(s): ${error.message}`,
                });
            } finally {
                showKnowledgeBaseSpinner(false);
                uploadForm.reset();
            }
        }
    }

    // --- Generate from Docs --- //
    if (generateDocsBtn) {
        generateDocsBtn.addEventListener("click", async () => {
            placeholder.classList.add("hidden");
            outputContainer.classList.add("hidden");
            loadingSpinner.classList.remove("hidden");
            generateBtn.disabled = true;
            generateDocsBtn.disabled = true;
            generateDocsBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';

            const data = {
                project_name: document.getElementById("project_name").value || "Project",
                recipient_type: document.getElementById("recipient_type").value,
                tone: document.getElementById("tone").value,
            };

            try {
                const response = await fetch("/generate_from_docs", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(data),
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(result.error || `HTTP error! status: ${response.status}`);
                }

                generatedTextElem.textContent = result.generated_text;
                outputContainer.classList.remove("hidden");
                outputContainer.classList.add('flipped');
                setTimeout(() => outputContainer.classList.remove('flipped'), 500);

            } catch (error) {
                console.error("Error:", error);
                alert(`An error occurred: ${error.message}`);
                placeholder.classList.remove("hidden");
            } finally {
                loadingSpinner.classList.add("hidden");
                generateBtn.disabled = false;
                generateDocsBtn.disabled = false;
                generateDocsBtn.innerHTML = '<i class="fas fa-file-alt"></i> Generate from Docs';
            }
        });
    }
    
    function showKnowledgeBaseSpinner(show) {
        // You might want a more specific spinner for the knowledge base section
        loadingSpinner.classList.toggle('hidden', !show);
        embedBtn.disabled = show;
    }
});
