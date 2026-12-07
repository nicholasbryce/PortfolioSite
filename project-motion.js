(() => {
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  if (!window.Highlight || !CSS.highlights) return;

  const untyped = new Highlight();
  CSS.highlights.set('project-untyped', untyped);

  document.querySelectorAll('.featured-project, .project-analysis').forEach((dropdown) => {
    const block = dropdown.querySelector('[data-terminal-type]');
    if (!block) return;

    let range;
    let frame;
    function finish() {
      cancelAnimationFrame(frame);
      if (range) untyped.delete(range);
    }

    dropdown.addEventListener('toggle', () => {
      finish();
      if (!dropdown.open || reduceMotion.matches) return;

      const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
      let offset = 0;
      const segments = [];
      for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (!node.data.trim()) continue;
        segments.push({ node, offset });
        offset += node.length;
      }
      if (!segments.length) return;

      const last = segments.at(-1).node;
      range = new Range();
      range.setStart(segments[0].node, 0);
      range.setEnd(last, last.length);
      untyped.add(range);

      const started = performance.now();
      const duration = Math.min(2600, Math.max(650, offset * 8));
      let segment = 0;
      function type(now) {
        const progress = Math.floor(offset * (now - started) / duration);
        if (progress >= offset || !dropdown.open || reduceMotion.matches) {
          finish();
          return;
        }
        while (segment + 1 < segments.length && segments[segment + 1].offset <= progress) {
          segment++;
        }
        const { node, offset: start } = segments[segment];
        range.setStart(node, progress - start);
        frame = requestAnimationFrame(type);
      }
      frame = requestAnimationFrame(type);
    });
  });
})();
