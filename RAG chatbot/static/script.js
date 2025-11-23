document.addEventListener('DOMContentLoaded', () => {
    const uploadForm = document.getElementById('uploadForm');
    const fileInput = document.getElementById('fileInput');
    const uploadStatus = document.getElementById('uploadStatus');
    const questionForm = document.getElementById('questionForm');
    const questionInput = document.getElementById('questionInput');
    const chatMessages = document.getElementById('chatMessages');
    const chatStatus = document.getElementById('chatStatus');

    // Handle file upload
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        uploadStatus.textContent = '';

        const formData = new FormData();
        if (fileInput.files.length > 0) {
            formData.append('file', fileInput.files[0]);
        } else {
            uploadStatus.textContent = 'Please select a file to upload.';
            uploadStatus.className = 'status-message error';
            return;
        }

        uploadStatus.textContent = 'Uploading and processing...';
        uploadStatus.className = 'status-message';

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData,
            });

            const data = await response.json();

            if (response.ok) {
                uploadStatus.textContent = data.message;
                uploadStatus.className = 'status-message success';
            } else {
                uploadStatus.textContent = data.error || 'An error occurred during upload.';
                uploadStatus.className = 'status-message error';
            }
        } catch (error) {
            console.error('Error during file upload:', error);
            uploadStatus.textContent = 'Network error or server unreachable.';
            uploadStatus.className = 'status-message error';
        }
    });

    // Handle question submission
    questionForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const question = questionInput.value.trim();
        if (!question) {
            chatStatus.textContent = 'Please enter a question.';
            chatStatus.className = 'status-message error';
            return;
        }

        // Display user's question
        appendMessage('user', question);
        questionInput.value = '';
        chatStatus.textContent = 'Thinking...';
        chatStatus.className = 'status-message';

        try {
            const response = await fetch('/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: question }),
            });

            const data = await response.json();

            if (response.ok) {
                appendMessage('bot', data.response);
                chatStatus.textContent = '';
            } else {
                chatStatus.textContent = data.error || 'An error occurred while getting a response.';
                chatStatus.className = 'status-message error';
            }
        } catch (error) {
            console.error('Error during question submission:', error);
            chatStatus.textContent = 'Network error or server unreachable.';
            chatStatus.className = 'status-message error';
        }
    });

    function appendMessage(sender, text) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('chat-message', sender);
        messageDiv.innerHTML = `<strong>${sender === 'user' ? 'You' : 'Bot'}:</strong> ${text}`;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight; // Scroll to bottom
    }
});
