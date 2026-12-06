// Open any collapsed sections enclosing a linked walkthrough step.
function revealWalkthroughStep() {
  let targetId;
  try {
    targetId = decodeURIComponent(window.location.hash.slice(1));
  } catch {
    return;
  }
  const target = document.getElementById(targetId);
  if (!target) return;

  let opened = false;
  for (let element = target; element; element = element.parentElement) {
    if (element instanceof HTMLDetailsElement && !element.open) {
      element.open = true;
      opened = true;
    }
  }
  if (opened) requestAnimationFrame(() => target.scrollIntoView({block: 'start'}));
}

revealWalkthroughStep();
window.addEventListener('hashchange', revealWalkthroughStep);
