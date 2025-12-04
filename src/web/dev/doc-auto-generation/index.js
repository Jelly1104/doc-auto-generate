function getPayload() {
  return {
    feature_name: document.getElementById('featureName').value,
    summary: document.getElementById('summary').value,
    background: document.getElementById('background').value,
    target_user: document.getElementById('targetUser').value,
    scenarios: document.getElementById('scenarios').value,
    success_criteria: document.getElementById('success').value,
  };
}

async function run() {
  const output = document.getElementById('output');
  const filesEl = document.getElementById('files');
  const errorEl = document.getElementById('error');
  output.textContent = '요청 중...';
  errorEl.textContent = '';
  filesEl.innerHTML = '';
  try {
    const res = await fetch('/api/doc_auto_generation/execute', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(getPayload()),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || '오류');
    output.textContent = JSON.stringify(data, null, 2);
    if (data.result) renderFiles(data.result);
  } catch (err) {
    output.textContent = '';
    errorEl.textContent = '오류: ' + (err?.message || '실패');
  }
}

function renderFiles(files) {
  const filesEl = document.getElementById('files');
  filesEl.innerHTML = '';
  files.forEach((file) => {
    const card = document.createElement('div');
    card.className = 'file-card';
    const title = document.createElement('h4');
    title.textContent = file.name;
    const path = document.createElement('div');
    path.style.fontSize = '12px';
    path.style.color = '#556';
    path.textContent = file.path;
    const actions = document.createElement('div');
    actions.className = 'file-actions';

    const previewBtn = document.createElement('button');
    previewBtn.className = 'ghost';
    previewBtn.textContent = '미리보기';
    previewBtn.onclick = () => showPreview(file);

    const downloadBtn = document.createElement('button');
    downloadBtn.className = 'primary';
    downloadBtn.textContent = '다운로드';
    downloadBtn.onclick = () => downloadFile(file);

    actions.appendChild(previewBtn);
    actions.appendChild(downloadBtn);
    card.appendChild(title);
    card.appendChild(path);
    card.appendChild(actions);
    filesEl.appendChild(card);
  });
}

function showPreview(file) {
  const win = window.open('', '_blank', 'width=800,height=600');
  if (!win) return;
  win.document.write('<pre style="white-space: pre-wrap; font-family: monospace;">' + escapeHtml(file.content) + '</pre>');
  win.document.close();
}

function downloadFile(file) {
  const blob = new Blob([file.content], { type: 'text/plain' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = file.name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

function downloadAll() {
  const output = document.getElementById('output').textContent;
  if (!output) return;
  try {
    const data = JSON.parse(output);
    if (!data.result) return;
    const combined = data.result.map((f) => `# ${f.name}\n\n${f.content}`).join('\n\n---\n\n');
    const blob = new Blob([combined], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'doc-auto-generation-all.txt';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  } catch (err) {
    console.error(err);
  }
}

function clearResults() {
  document.getElementById('output').textContent = '(응답이 여기 표시됩니다)';
  document.getElementById('files').innerHTML = '';
  document.getElementById('error').textContent = '';
}

function escapeHtml(str) {
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
