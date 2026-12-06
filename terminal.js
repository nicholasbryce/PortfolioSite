(() => {
  const header = document.querySelector('.portfolio-nav');
  if (!header) return;

  header.insertAdjacentHTML('afterend', `
    <section class="terminal-console" aria-label="Portfolio command prompt">
      <div class="terminal-output" role="log" aria-live="polite" hidden></div>
      <form class="terminal-command">
        <label for="portfolio-command" aria-label="Portfolio command"><span aria-hidden="true">guest@portfolio:~ $</span></label>
        <input id="portfolio-command" name="command" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="64" placeholder="Type help for commands" enterkeyhint="go">
        <button type="submit">Run</button>
      </form>
    </section>
  `);

  const consolePanel = header.nextElementSibling;
  const form = consolePanel.querySelector('form');
  const input = form.elements.command;
  const output = consolePanel.querySelector('.terminal-output');
  const routes = new Map([
    ['home', 'index.html'],
    ['projects', 'case-studies.html'],
    ['contact', 'contact.html'],
    ['open ai', 'case-studies.html#knowledge-base'],
    ['open data', 'case-studies.html#reconciliation'],
    ['open procurement', 'case-studies.html#procurement'],
  ]);
  const history = [];
  let historyIndex = 0;

  function write(lines) {
    output.hidden = false;
    for (const [index, text] of lines.entries()) {
      const line = document.createElement('p');
      line.textContent = text;
      line.style.setProperty('--terminal-delay', `${Math.min(index, 4) * 45}ms`);
      output.append(line);
    }
    while (output.children.length > 20) output.firstElementChild.remove();
    output.scrollTop = output.scrollHeight;
  }

  form.addEventListener('submit', event => {
    event.preventDefault();
    const command = input.value.trim().toLowerCase().replace(/\s+/g, ' ');
    if (!command) return;
    if (history.at(-1) !== command) history.push(command);
    if (history.length > 20) history.shift();
    historyIndex = history.length;
    input.value = '';

    if (routes.has(command)) {
      window.location.assign(routes.get(command));
    } else if (command === 'clear') {
      output.replaceChildren();
      output.hidden = true;
    } else if (command === 'help') {
      write([
        '$ help',
        'home · projects · contact',
        'open ai · open data · open procurement',
        'clear · clear this output',
      ]);
    } else {
      write([`$ ${command}`, 'Unknown command. Type help to see the available commands.']);
    }
  });

  input.addEventListener('keydown', event => {
    if (!history.length || !['ArrowUp', 'ArrowDown'].includes(event.key)) return;
    event.preventDefault();
    const next = historyIndex + (event.key === 'ArrowUp' ? -1 : 1);
    historyIndex = Math.max(0, Math.min(history.length, next));
    input.value = history[historyIndex] || '';
    input.setSelectionRange(input.value.length, input.value.length);
  });

  // Use a content-only entrance when the browser skips the cross-page transition.
  function showPageEntrance(event) {
    if (event.viewTransition || event.persisted || !document.referrer) return;
    if (new URL(document.referrer).origin !== window.location.origin) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const main = document.querySelector('main');
    if (main) {
      main.classList.add('terminal-page-entrance');
      main.addEventListener('animationend', () => {
        main.classList.remove('terminal-page-entrance');
      }, {once: true});
    }
  }

  const pageEvent = 'onpagereveal' in window ? 'pagereveal' : 'pageshow';
  window.addEventListener(pageEvent, showPageEntrance, {once: true});
})();
