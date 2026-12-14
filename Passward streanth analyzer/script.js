const pwInput = document.getElementById('pwInput');
const toggleBtn = document.getElementById('toggleBtn');
const meterFill = document.getElementById('meterFill');
const strengthLabel = document.getElementById('strengthLabel');
const scoreVal = document.getElementById('scoreVal');
const entropyVal = document.getElementById('entropyVal');
const crackVal = document.getElementById('crackVal');
const entropyBits = document.getElementById('entropyBits');
const feedbackList = document.getElementById('feedbackList');
const varietyRow = document.getElementById('varietyRow');

const STRENGTH_COLORS = {
  "None": "#334155",
  "Very Weak": "#e5484d",
  "Weak": "#f2994a",
  "Medium": "#e8c547",
  "Strong": "#6fcf97",
  "Very Strong": "#4fd1c5"
};

// build the 24 entropy "bit" blocks once
const TOTAL_BITS = 24;
for (let i = 0; i < TOTAL_BITS; i++) {
  const b = document.createElement('div');
  b.className = 'bit';
  entropyBits.appendChild(b);
}
const bitEls = entropyBits.querySelectorAll('.bit');

let debounceTimer = null;

toggleBtn.addEventListener('click', () => {
  const isVisible = pwInput.classList.toggle('visible');
  toggleBtn.textContent = isVisible ? 'hide' : 'show';
});

pwInput.addEventListener('input', () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => analyze(pwInput.value), 120);
});

async function analyze(password) {
  if (password.length === 0) {
    resetUI();
    return;
  }

  try {
    const res = await fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password })
    });
    const data = await res.json();
    updateUI(data);
  } catch (err) {
    console.error('Analysis failed:', err);
  }
}

function updateUI(data) {
  const color = STRENGTH_COLORS[data.strength] || "#334155";
  document.documentElement.style.setProperty('--current', color);

  meterFill.style.width = data.score + '%';
  strengthLabel.textContent = data.strength;

  scoreVal.innerHTML = data.score + '<span class="unit">/100</span>';
  entropyVal.innerHTML = data.entropy + '<span class="unit">bits</span>';
  crackVal.textContent = data.crack_time;

  const litBits = Math.round((Math.min(data.entropy, 96) / 96) * TOTAL_BITS);
  bitEls.forEach((bit, i) => {
    bit.classList.toggle('on', i < litBits);
  });

  const variety = data.variety || {};
  varietyRow.querySelectorAll('.chip').forEach(chip => {
    const key = chip.dataset.key;
    chip.classList.toggle('active', !!variety[key]);
  });

  feedbackList.innerHTML = '';
  data.feedback.forEach(msg => {
    const li = document.createElement('li');
    li.textContent = msg;
    if (msg.toLowerCase().includes('great job')) {
      li.className = 'fb-good';
    }
    feedbackList.appendChild(li);
  });
}

function resetUI() {
  document.documentElement.style.setProperty('--current', '#334155');
  meterFill.style.width = '0%';
  strengthLabel.textContent = '—';
  scoreVal.innerHTML = '0<span class="unit">/100</span>';
  entropyVal.innerHTML = '0<span class="unit">bits</span>';
  crackVal.textContent = '—';
  bitEls.forEach(bit => bit.classList.remove('on'));
  varietyRow.querySelectorAll('.chip').forEach(chip => chip.classList.remove('active'));
  feedbackList.innerHTML = '<li class="fb-idle">Feedback will appear here as you type.</li>';
}
