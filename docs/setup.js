const setupLabels = document.documentElement.lang === 'en'
  ? {
      terminal: 'Terminal · First install',
      config: 'Copy JSON',
      commands: 'Copy commands',
      copied: 'Copied',
      manual: 'Copy manually',
    }
  : {
      terminal: '终端 · 首次安装',
      config: '复制配置',
      commands: '复制命令',
      copied: '已复制',
      manual: '请手动复制',
    };

// Manual selection also works on file URLs and HTTP origins without clipboard access.
async function copySnippet(button, code) {
  if (typeof navigator.clipboard?.writeText === 'function') {
    try {
      await navigator.clipboard.writeText(code.textContent);
      if (code.getClientRects().length) {
        button.textContent = setupLabels.copied;
      }
      return;
    } catch {
      // A denied permission uses the same selection fallback as a missing API.
    }
  }
  if (code.getClientRects().length) {
    window.getSelection().selectAllChildren(code);
    button.textContent = setupLabels.manual;
  }
}

for (const button of document.querySelectorAll('[data-copy-id]')) {
  const code = document.getElementById(button.dataset.copyId);
  button.addEventListener('click', () => copySnippet(button, code));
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
    copySetup.textContent = isConfig ? setupLabels.config : setupLabels.commands;
  }

  // Back navigation can restore form values after the script first runs.
  syncClient();
  if (root.dataset.initialized) {
    return;
  }
  root.dataset.initialized = 'true';
  clients.addEventListener('change', syncClient);

  copySetup.addEventListener('click', () => {
    const code = root.querySelector('[data-client]:not([hidden]) pre');
    copySnippet(copySetup, code);
  });
}

initializeSetup();
window.addEventListener('pageshow', initializeSetup);
