(() => {
  const lab = document.querySelector('[data-lab="handoff"]');
  const find = selector => lab.querySelector(selector);
  const sides = [...lab.querySelectorAll('[data-side]')];
  const probes = [...lab.querySelectorAll('[data-probe]')];
  const hex = value => '0x' + value.toString(16).toUpperCase().padStart(2, '0');
  let bit = null;
  let probe = 0;
  const bits = Array.from({length: 8}, (_, i) => {
    const n = 7 - i;
    const button = document.createElement('button');
    button.type = 'button';
    button.innerHTML = '<small>b' + n + '</small><strong></strong>';
    button.addEventListener('click', () => { bit = n; render(); });
    find('.bits').append(button);
    return button;
  });
  function render() {
    const address = find('[data-address]').value;
    const written = Number(find('[data-pattern]').value);
    const observed = address === '0x1000' ? written & ~4 : written;
    find('[data-expected]').textContent = hex(written);
    find('[data-observed]').textContent = hex(observed);
    bits.forEach((button, i) => {
      const n = 7 - i;
      const from = (written >> n) & 1;
      const to = (observed >> n) & 1;
      button.querySelector('strong').textContent = from === to ? String(to) : from + '→' + to;
      button.classList.toggle('mismatch', from !== to);
      button.setAttribute('aria-pressed', String(bit === n));
      button.setAttribute('aria-label', 'Bit ' + n + ', wrote ' + from + ', read ' + to);
    });
    const delta = written ^ observed;
    find('[data-bitnote]').textContent = bit === null
      ? (delta ? 'One bit differs. Inspect the highlighted transition.' : 'All eight bits match for this address and pattern.')
      : 'Bit ' + bit + ' was written as ' + ((written >> bit) & 1) + ' and read as ' + ((observed >> bit) & 1) + '. ' +
        ((delta >> bit) & 1 ? 'Try the same pattern at the neighboring address.' : 'These values match.');
    find('[data-case]').textContent = address + '  /  write ' + hex(written) + '  /  read ' + hex(observed);
    const messages = [
      'The input monitor sees ' + hex(written) + ' written to ' + address + '. This is the reference byte.',
      'The read monitor sees ' + hex(observed) + ' returned from ' + address + '. ' + (delta ? 'This is the first probe that sees a mismatch.' : 'The return matches the input.'),
      'Expected ' + hex(written) + ' XOR observed ' + hex(observed) + ' = ' + hex(delta) + '. ' + (delta ? 'The checker flags bit 2.' : 'The checker accepts the byte.')
    ];
    find('[data-probenote]').textContent = messages[probe];
    probes.forEach((button, i) => button.setAttribute('aria-pressed', String(i === probe)));
  }
  function switchSide(side, moveFocus) {
    find('[data-bench]').hidden = side !== 'bench';
    find('[data-sim]').hidden = side !== 'sim';
    sides.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.side === side)));
    if (moveFocus) sides.find(button => button.dataset.side === side).focus();
    render();
  }
  sides.forEach(button => button.addEventListener('click', () => switchSide(button.dataset.side, false)));
  probes.forEach((button, i) => button.addEventListener('click', () => { probe = i; render(); }));
  find('[data-transfer]').addEventListener('click', () => { probe = 0; switchSide('sim', true); });
  find('[data-return]').addEventListener('click', () => switchSide('bench', true));
  lab.addEventListener('change', render);
  render();
  lab.hidden = false;
})();
