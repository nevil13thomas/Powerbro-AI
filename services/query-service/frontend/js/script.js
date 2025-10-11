const sendBtn = document.getElementById('sendBtn');
const queryInput = document.getElementById('queryInput');
const chatContainer = document.getElementById('chatContainer');

function appendMessage(role, text) {
  const msg = document.createElement('div');
  msg.className = 'message ' + role;
  msg.textContent = text;
  chatContainer.appendChild(msg);
  chatContainer.scrollTop = chatContainer.scrollHeight;
}

function appendThinking() {
  const loader = document.createElement('div');
  loader.className = 'thinking';
  const status = document.createElement('div');
  status.className = 'status';
  status.textContent = '🤔 Thinking... or maybe cooking something up!';
  const wrap = document.createElement('div');
  wrap.appendChild(loader);
  wrap.appendChild(status);
  wrap.style.alignSelf = 'flex-start';
  wrap.style.display = 'flex';
  wrap.style.flexDirection = 'column';
  chatContainer.appendChild(wrap);
  chatContainer.scrollTop = chatContainer.scrollHeight;
  return wrap;
}

async function sendQuery() {
  const query = queryInput.value.trim();
  if (!query) return;
  appendMessage('user', query);
  queryInput.value = '';

  const loader = appendThinking();

  try {
    const res = await fetch('/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query })
    });

    const data = await res.json();
    chatContainer.removeChild(loader);
    appendMessage('bot', data.answer || "⚠️ No answer field in response");
  } catch (err) {
    chatContainer.removeChild(loader);
    appendMessage('bot', '⚠️ Could not reach server: ' + err.message);
  }
}

sendBtn.addEventListener('click', sendQuery);
queryInput.addEventListener('keypress', e => {
  if (e.key === 'Enter') sendQuery();
});

