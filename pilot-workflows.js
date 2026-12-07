(() => {
  const workflow = document.querySelector('[data-workflow]');
  if (!workflow) return;

  const controls = workflow.querySelector('form');
  const readout = workflow.querySelector('.pilot-readout');
  const money = new Intl.NumberFormat('en-CA', {
    style: 'currency', currency: 'CAD', maximumFractionDigits: 0,
  });

  function evaluatePilot({ qualification, cohort }) {
    const routine = cohort === 'standard';
    const qualified = qualification === 'ready';
    const assisted = routine ? { correct: 19, guesses: 0, minutes: 26 }
      : { correct: 16, guesses: 2, minutes: 41 };
    const manual = routine ? { correct: 18, guesses: 0, minutes: 42 }
      : { correct: 19, guesses: 0, minutes: 52 };
    const passes = assisted.correct >= 18 && !assisted.guesses && assisted.minutes < manual.minutes;
    return {
      decision: !qualified ? 'Continue discovery' : passes ? 'Pilot this cohort' : 'Hold this cohort',
      detail: !qualified ? 'Confirm the budget, who can authorize the pilot, and when a decision is needed before booking kickoff.'
        : passes ? 'Run a small, reviewer-gated pilot. Keep policy conflicts out of scope.'
          : 'Send the conflicting examples to Product. Add a current-policy check and retest before launch.',
      metrics: [
        ['Grounded answers', `${manual.correct}/20 manual → ${assisted.correct}/20 assisted`],
        ['Unsafe guesses', `${manual.guesses} manual → ${assisted.guesses} assisted`],
        ['Review time', `${manual.minutes} min manual → ${assisted.minutes} min assisted`],
      ],
    };
  }

  function evaluateFinance({ scenario, volume }) {
    const outcomes = {
      clean: ['Eligible to post', 'LIC-101 maps to verified project P-410. The $125 charge is eligible for the sandbox export.', '$125'],
      missing: ['Hold for owner review', 'LIC-102 has a valid $84 charge and no project owner. Keep it out of the export until Finance confirms the mapping.', '$0'],
      duplicate: ['Reject the duplicate group', 'LIC-103 appears against two projects. Flag both source rows for reconciliation and post neither.', '$0'],
    };
    const [decision, detail, postable] = outcomes[scenario];
    const hours = Number(volume) * (4 - 1.5) / 60;
    return {
      decision, detail,
      metrics: [
        ['Sandbox posting', postable],
        ['Estimated monthly time saved', `${hours.toFixed(1)} hours`],
        ['Estimated monthly net value', money.format(hours * 60 - 600)],
      ],
    };
  }

  function evaluateRollout({ segment, checkpoint }) {
    const cohorts = {
      repeat: { early: [58, 12, 9, 0], later: [79, 12, 7, 0] },
      new: { early: [46, 20, 16, 1], later: [66, 20, 14, 0] },
    };
    const [adoption, baseline, assisted, bypasses] = cohorts[segment][checkpoint];
    const faster = (baseline - assisted) / baseline;
    const expand = adoption >= 70 && faster >= .25 && !bypasses;
    return {
      decision: bypasses ? 'Pause and repair controls' : expand ? 'Expand to the next cohort' : 'Keep the pilot scoped',
      detail: bypasses ? 'Inspect the bypass in the audit trail and rerun approval tests before accepting new intake.'
        : expand ? 'Add another repeat-purchase team. Keep new suppliers in specialist review.'
          : 'At least one expansion threshold is unmet. Use requester feedback to address the gap and measure again at the next checkpoint.',
      metrics: [
        ['Eligible requests using the workflow', `${adoption}%`],
        ['Median approval time', `${baseline} h → ${assisted} h · ${Math.round(faster * 100)}% faster`],
        ['Bypassed approvals', String(bypasses)],
      ],
    };
  }

  const evaluate = { pilot: evaluatePilot, finance: evaluateFinance, rollout: evaluateRollout }[workflow.dataset.workflow];

  function render() {
    const { decision, detail, metrics } = evaluate(Object.fromEntries(new FormData(controls)));
    readout.innerHTML = `
      <strong class="pilot-decision">[ ${decision} ]</strong>
      <p>${detail}</p>
      <dl class="pilot-metrics">${metrics.map(([label, value]) => `
        <div><dt>${label}</dt><dd>${value}</dd></div>`).join('')}</dl>`;
  }

  controls.addEventListener('change', render);
  render();
})();
