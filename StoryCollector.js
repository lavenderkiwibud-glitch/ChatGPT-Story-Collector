
(() => {
  const messages = new Map();

  if (window.storyCollector) {
    if (typeof window.storyCollector.restart === "function") {
      window.storyCollector.restart();
    } else {
      console.warn("An older collector is loaded. Refresh once to install the updated version.");
    }
    return;
  }

  // Translate rendered HTML into Markdown without rewriting story text.
  function htmlToMarkdown(html) {
    const container = document.createElement('div');
    container.innerHTML = html;

    function convert(node, listDepth = 0) {
      if (node.nodeType === Node.TEXT_NODE) return node.textContent || '';
      if (node.nodeType !== Node.ELEMENT_NODE) return '';

      const tag = node.tagName.toLowerCase();

      // ChatGPT sometimes renders scene dividers as custom components.
      if (node.getAttribute('data-d-component') === 'divider') {
        return '\n\n---\n\n';
      }

      // Handle code blocks before visiting their children to avoid doubling code.
      if (tag === 'pre') {
        const code = node.querySelector('code');
        const languageClass = [...(code?.classList || [])]
          .find(name => name.startsWith('language-'));
        const language = languageClass
          ? languageClass.slice('language-'.length) : '';
        const source = (code || node).textContent.replace(/\n$/, '');
        const ticks = '`'.repeat(Math.max(3, ...[...source.matchAll(/`+/g)]
          .map(match => match[0].length + 1)));
        return `\n\n${ticks}${language}\n${source}\n${ticks}\n\n`;
      }

      if (tag === 'ul' || tag === 'ol') {
        const ordered = tag === 'ol';
        const start = ordered ? Number(node.getAttribute('start') || 1) : 1;
        const items = [...node.children].filter(child => child.tagName === 'LI');
        const indent = '  '.repeat(listDepth);
        const lines = items.map((item, index) => {
          const marker = ordered ? `${start + index}. ` : '- ';
          const parts = [...item.childNodes].map(child =>
            child.nodeType === Node.ELEMENT_NODE &&
            ['UL', 'OL'].includes(child.tagName)
              ? convert(child, listDepth + 1).trimEnd()
              : convert(child, listDepth)
          );
          const nested = parts.filter(part => /^\n\s*[-\d]/.test(part));
          const main = parts.filter(part => !nested.includes(part)).join('').trim();
          return indent + marker + main +
            (nested.length ? '\n' + nested.map(x => x.trimStart()).join('\n') : '');
        });
        return '\n' + lines.join('\n') + '\n\n';
      }

      const content = [...node.childNodes]
        .map(child => convert(child, listDepth)).join('');

      switch (tag) {
        case 'h1': case 'h2': case 'h3':
        case 'h4': case 'h5': case 'h6':
          return '\n\n' + '#'.repeat(Number(tag[1])) + ' ' +
            content.trim() + '\n\n';
        case 'em': case 'i': return '*' + content + '*';
        case 'strong': case 'b': return '**' + content + '**';
        case 'del': case 's': case 'strike': return '~~' + content + '~~';
        case 'p': return content.trim() + '\n\n';
        case 'br': return '\n';
        case 'hr': return '\n\n---\n\n';
        case 'code': {
          const ticks = '`'.repeat(Math.max(1, ...[...content.matchAll(/`+/g)]
            .map(match => match[0].length + 1)));
          return ticks + (content.includes('`') ? ' ' + content + ' ' : content) + ticks;
        }
        case 'blockquote':
          return '\n\n' + content.trim().split('\n')
            .map(line => '> ' + line).join('\n') + '\n\n';
        case 'a': {
          const href = node.getAttribute('href');
          return href ? `[${content.trim()}](${href})` : content;
        }
        default: return content;
      }
    }

    return [...container.childNodes].map(node => convert(node)).join('')
      .replace(/\n{3,}/g, '\n\n').trim();
  }

  // Checkpoints are full JSON snapshots, saved through Opera GX downloads.
  const checkpointEvery = 50;
  const checkpointIntervalMs = 10 * 60 * 1000;
  let lastCheckpointCount = 0;
  let lastCheckpointAt = Date.now();
  let checkpointBusy = false;

  function saveFile(contents, filename, type) {
    const blob = new Blob([contents], { type });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  }

  function checkpoint(force = false) {
    if (checkpointBusy) return;
    const count = messages.size;
    const now = Date.now();
    if (!count || (!force && count <= lastCheckpointCount)) return;
    if (!force && count - lastCheckpointCount < checkpointEvery &&
        now - lastCheckpointAt < checkpointIntervalMs) return;

    checkpointBusy = true;
    try {
      const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
      const backup = {
        version: 2,
        exportedAt: new Date().toISOString(),
        conversationUrl: location.href,
        count,
        messages: [...messages.values()]
      };
      saveFile(JSON.stringify(backup, null, 2),
        `story-checkpoint-${String(count).padStart(5, '0')}-${timestamp}.json`,
        'application/json');
      lastCheckpointCount = count;
      lastCheckpointAt = now;
      console.log(`Checkpoint download requested: ${count} messages.`);
    } finally {
      checkpointBusy = false;
    }
  }

  function capture() {
    const selector =
      '[data-user-message-bubble], [data-response-body]';

    document.querySelectorAll(selector).forEach(element => {
      if (!element.textContent.trim()) return;

      const turn = element.closest('[data-turn-key]');
      if (!turn) return;

      const role = element.matches('[data-user-message-bubble]')
        ? 'user'
        : 'assistant';

      const id = turn.getAttribute('data-turn-key');
      const key = id + ':' + role;

      const entry = {
        id,
        role,
        text: element.textContent,
        html: element.innerHTML
      };

      const previous = messages.get(key);

      if (!previous || entry.text.length > previous.text.length) {
        messages.set(key, entry);
      }
    });
    checkpoint();
  }

  let scheduled = false;

  const observer = new MutationObserver(() => {
    if (scheduled) return;
    scheduled = true;

    setTimeout(() => {
      scheduled = false;
      capture();
    }, 100);
  });

  capture();

  // A periodic check also saves progress during slow stretches of scrolling.
  let checkpointTimer = null;
  let running = false;

  function restart() {
    if (running) {
      console.log('Story Collector is already active; continuing with saved messages.');
      capture();
      return;
    }
    observer.observe(document.body, {
      childList: true,
      subtree: true,
      characterData: true
    });
    checkpointTimer = setInterval(() => {
      capture();
      checkpoint();
    }, 60 * 1000);
    running = true;
    capture();
    console.log(`Story Collector resumed with ${messages.size} messages.`);
  }

  restart();

  window.storyCollector = {
    messages,

    status() {
      capture();
      const all = [...messages.values()];
      const result = {
        total: all.length,
        user: all.filter(x => x.role === 'user').length,
        assistant: all.filter(x => x.role === 'assistant').length
      };
      console.table(result);
      return result;
    },

    stop() {
      capture();
      observer.disconnect();
      clearInterval(checkpointTimer);
      checkpointTimer = null;
      running = false;
      checkpoint(true);
      console.log('Collector paused. Press F10 to resume without refreshing.');
    },

    restart() {
      restart();
    },

    checkpoint() {
      capture();
      checkpoint(true);
    },

    // Run from Console: storyCollector.restore()
    // Select a JSON backup made for THIS conversation.
    restore() {
      const picker = document.createElement('input');
      picker.type = 'file';
      picker.accept = '.json,application/json';
      picker.style.display = 'none';
      document.body.appendChild(picker);
      picker.addEventListener('change', async () => {
        try {
          const file = picker.files?.[0];
          if (!file) return;
          const backup = JSON.parse(await file.text());
          if (!Array.isArray(backup.messages) ||
              !backup.messages.every(m => m && typeof m.id === 'string' &&
                ['user', 'assistant'].includes(m.role) &&
                typeof m.text === 'string' && typeof m.html === 'string')) {
            throw new Error('Not a valid Story Collector JSON backup.');
          }
          if (backup.conversationUrl &&
              new URL(backup.conversationUrl).pathname !== location.pathname) {
            throw new Error('This checkpoint belongs to another conversation.');
          }
          // Merge, rather than replace, anything captured in this session.
          for (const entry of backup.messages) {
            const key = entry.id + ':' + entry.role;
            const old = messages.get(key);
            if (!old || entry.text.length > old.text.length) {
              messages.set(key, entry);
            }
          }
          lastCheckpointCount = messages.size;
          lastCheckpointAt = Date.now();
          console.log(`Restored/merged ${backup.messages.length} entries; ${messages.size} total.`);
          this.status();
        } catch (error) {
          console.error('Restore failed:', error);
        } finally {
          picker.remove();
        }
      }, { once: true });
      picker.click();
    },

    download() {
      capture();
      const all = [...messages.values()];
      const backup = {
        version: 1,
        exportedAt: new Date().toISOString(),
        conversationUrl: location.href,
        count: all.length,
        messages: all
      };
      const blob = new Blob(
        [JSON.stringify(backup, null, 2)],
        { type: 'application/json' }
      );
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'chatgpt-conversation-backup.json';
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      console.log(`Downloaded ${all.length} messages!`);
    },

    downloadMarkdown() {
      capture();
      const all = [...messages.values()];
      const sections = all.map((message, index) => {
        const role = message.role === 'user' ? 'User' : 'Assistant';
        const body = htmlToMarkdown(message.html);
        return `### Message ${index + 1} — ${role}\n\n${body}`;
      });
      const markdown =
        '# ChatGPT Conversation Archive\n\n' +
        `Total messages: ${all.length}\n\n` +
        sections.join('\n\n---\n\n') + '\n';
      const blob = new Blob(
        [markdown],
        { type: 'text/markdown;charset=utf-8' }
      );
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'chatgpt-conversation.md';
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      console.log(`Downloaded ${all.length} messages as Markdown!`);
    }
  };

  console.log('Story Collector is running!');
  storyCollector.status();
})();
