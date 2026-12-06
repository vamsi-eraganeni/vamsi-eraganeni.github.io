(() => {
  const lab = document.querySelector('[data-lab="fifo"]');
  const board = lab.querySelector('.wave-board');
  const signals = ['Write pointer', 'Sync stage 1', 'Sync stage 2', 'Read empty', 'Word pending'];
  const events = ['Reset', 'Write edge', 'Read edge 1', 'Read edge 2', 'Read edge 3', 'Read edge 4'];
  const notes = [
    'Both pointers start at zero. The registered empty flag is high.',
    'The writer stores 0xA5. The reader still sees the old write pointer.',
    'The first synchronizer stage samples the new write pointer.',
    'The second stage takes the pointer. The empty register sampled the previous second-stage value.',
    'The empty flag drops. The held request can now be accepted on the next read edge.',
    'The reader accepts 0xA5. Its pointer catches up and the empty flag rises again.'
  ];
  const history = [[0,0,0,1,0], [1,0,0,1,1]];
  let read = 0;
  for (let edge = 0; edge < 4; edge++) {
    const [write, stage1, stage2, empty] = history[history.length - 1];
    if (!empty) read++;
    history.push([write, write, stage1, Number(read === stage2), write - read]);
  }
  const lanes = signals.map(name => {
    const row = document.createElement('div');
    row.className = 'wave-row';
    row.innerHTML = '<span></span><svg viewBox="0 0 600 28" preserveAspectRatio="none" aria-hidden="true"><path/></svg><b></b>';
    row.querySelector('span').textContent = name;
    board.append(row);
    return row;
  });
  let step = 0;
  function draw() {
    lanes.forEach((row, signal) => {
      const level = state => state[signal] ? 5 : 23;
      let path = 'M0 ' + level(history[0]);
      for (let i = 0; i <= step; i++) path += ' V' + level(history[i]) + ' H' + ((i+1)*100);
      row.querySelector('path').setAttribute('d', path);
      row.querySelector('b').textContent = history[step][signal];
    });
    lab.querySelector('[data-event]').textContent = events[step];
    lab.querySelector('[data-note]').textContent = notes[step];
    lab.querySelector('[data-forward]').textContent = step === 0 ? 'Write 0xA5' : step === 5 ? 'Replay from reset' : 'Step read clock';
    lab.querySelector('[data-back]').disabled = step === 0;
  }
  lab.querySelector('[data-forward]').addEventListener('click', () => { step = (step + 1) % history.length; draw(); });
  lab.querySelector('[data-back]').addEventListener('click', () => { step = Math.max(0, step - 1); draw(); });
  draw();
  lab.hidden = false;
})();
