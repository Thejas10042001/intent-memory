const englishSetup = document.documentElement.lang === 'en';
const setupLabels = englishSetup
  ? {
      terminal: 'Terminal · First setup',
      config: 'Cursor JSON',
      commands: 'setup commands',
      demo: 'demo command',
      skill: 'clone command',
    }
  : {
      terminal: '终端 · 首次接入',
      config: '配置 JSON',
      commands: '接入命令',
      demo: '示例命令',
      skill: '克隆命令',
    };

function copyLabel(step, status = 'ready') {
  const actions = englishSetup
    ? { ready: 'Copy ', done: 'Copied ', manual: 'Manually copy ' }
    : { ready: '复制', done: '已复制', manual: '请手动复制' };
  return actions[status] + step;
}

// Switching clients invalidates pending clipboard feedback, even after switching back.
const pendingCopies = new WeakMap();

async function copySnippet(button, code, step) {
  const request = {};
  pendingCopies.set(button, request);
  let copied = false;
  if (typeof navigator.clipboard?.writeText === 'function') {
    try {
      await navigator.clipboard.writeText(code.textContent);
      copied = true;
    } catch {
      // Denied permission and HTTP origins without clipboard access use manual selection.
    }
  }
  if (pendingCopies.get(button) !== request || !code.getClientRects().length) {
    return;
  }
  if (!copied) {
    window.getSelection()?.selectAllChildren(code);
  }
  button.textContent = copyLabel(step, copied ? 'done' : 'manual');
}

for (const button of document.querySelectorAll('[data-copy-id]')) {
  const code = document.getElementById(button.dataset.copyId);
  const step = code.id === 'demo-command' ? setupLabels.demo : setupLabels.skill;
  button.addEventListener('click', () => copySnippet(button, code, step));
}

function initializeSetup() {
  const root = document.querySelector('#install .connect');
  if (!root) {
    return;
  }
  const clients = root.querySelector('.clients');
  const copySetup = document.getElementById('copy-setup');
  const setupLabel = document.getElementById('setup-label');

  function syncClient() {
    const selected = clients.querySelector('input:checked').value;
    for (const panel of root.querySelectorAll('[data-client]')) {
      panel.hidden = panel.dataset.client !== selected;
    }
    const isConfig = selected === 'cursor';
    setupLabel.textContent = isConfig ? '.cursor/mcp.json' : setupLabels.terminal;
    pendingCopies.delete(copySetup);
    copySetup.textContent = copyLabel(isConfig ? setupLabels.config : setupLabels.commands);
  }

  // Back navigation can restore form values after the script first runs.
  syncClient();
  if (root.dataset.initialized) {
    return;
  }
  root.dataset.initialized = 'true';
  clients.addEventListener('change', syncClient);

  copySetup.addEventListener('click', () => {
    const panel = root.querySelector('[data-client]:not([hidden])');
    const step = panel.dataset.client === 'cursor' ? setupLabels.config : setupLabels.commands;
    copySnippet(copySetup, panel.querySelector('pre'), step);
  });
}

initializeSetup();
window.addEventListener('pageshow', initializeSetup);
