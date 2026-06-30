const API = 'http://127.0.0.1:8000';

async function uploadFile() {
  const file = document.getElementById('fileInput').files[0];
  const status = document.getElementById('uploadStatus');
  if (!file) { status.textContent = 'Please select a PDF file.'; return; }

  status.textContent = 'Uploading...';
  const form = new FormData();
  form.append('file', file);

  try {
    const res = await fetch(API + '/api/upload', { method: 'POST', body: form });
    const data = await res.json();
    status.textContent = res.ok
      ? '✅ ' + data.message + ' (' + data.chunks_stored + ' chunks stored)'
      : '❌ ' + data.detail;
  } catch (e) {
    status.textContent = '❌ Upload failed. Is the backend running on port 8000?';
  }
}

async function askQuestion() {
  const question = document.getElementById('questionInput').value.trim();
  if (!question) return;

  const answerCard = document.getElementById('answerCard');
  const answerText = document.getElementById('answerText');
  const sourcesText = document.getElementById('sourcesText');

  answerText.textContent = 'Thinking...';
  answerCard.style.display = 'block';

  try {
    const res = await fetch(API + '/api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question })
    });
    const data = await res.json();
    answerText.textContent = data.answer;
    sourcesText.textContent = data.sources.length
      ? '📄 Sources: ' + data.sources.join(', ')
      : '';
  } catch (e) {
    answerText.textContent = '❌ Error connecting to server. Is the backend running?';
  }
}
