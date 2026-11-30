// Help Me AI - frontend. Talks to the PHP files in /api (which use MySQL and the Python AI service).
let lang = localStorage.getItem('lang') || 'ar';
let busy = false;

const T = {
  ar: { auth: 'تسجيل الدخول', email: 'الإيميل', pass: 'كلمة السر (٦ حروف على الأقل)', login: 'دخول', register: 'حساب جديد', logout: 'خروج',
        sources: 'المصادر', name: 'اسم المصدر', paste: 'الصق النص هنا', add: 'أضف المصدر', hint: 'ملفات PDF مش مدعومة: انسخ النص والصقه. ملفات txt/md بس.',
        chat: 'الشات', ph: 'اكتب سؤالك', send: 'ابعت', remove: 'احذف', typing: 'بكتب... (أول مرة ممكن تاخد دقيقة)', other: 'English',
        hello: 'أهلاً! أنا Help Me AI. ضيف مصادرك واسألني عنها.', summary: 'تلخيص', points: 'نقاط مهمة', guide: 'ملخص للمذاكرة', quiz: 'اختبرني',
        bad: 'الإيميل أو كلمة السر غلط.', exists: 'الإيميل ده مسجل قبل كده.', badInput: 'اكتب إيميل صحيح وكلمة سر ٦ حروف على الأقل.',
        aiDown: 'مش قادر أوصل للذكاء الاصطناعي دلوقتي. جرب بعد شوية.', check: 'تصحيح', score: 'نتيجتك: ', needSrc: 'ضيف مصدر الأول.',
        engineTag: '🧠 من محرّكي أنا', learnedTag: '📚 من ذاكرتي (اتعلمتها)', teacherTag: '🤖 سألت المدرّس الذكي',
        learned: (n) => '🎓 اتعلم ' + n + ' إجابة',
        footer: 'مشروع مدرسي. الردود من ذكاء اصطناعي وممكن تغلط.' },
  en: { auth: 'Sign in', email: 'Email', pass: 'Password (6+ characters)', login: 'Log in', register: 'Sign up', logout: 'Log out',
        sources: 'Sources', name: 'Source name', paste: 'Paste text here', add: 'Add source', hint: 'PDF is not supported: copy the text and paste it. txt/md files only.',
        chat: 'Chat', ph: 'Type your question', send: 'Send', remove: 'Remove', typing: 'Typing... (first request may take a minute)', other: 'عربي',
        hello: 'Hi! I am Help Me AI. Add your sources and ask about them.', summary: 'Summary', points: 'Key points', guide: 'Study guide', quiz: 'Quiz me',
        bad: 'Wrong email or password.', exists: 'This email is already registered.', badInput: 'Enter a valid email and a password of 6+ characters.',
        aiDown: 'Cannot reach the AI right now. Try again soon.', check: 'Check', score: 'Score: ', needSrc: 'Add a source first.',
        engineTag: '🧠 my own engine', learnedTag: '📚 from my memory (learned)', teacherTag: '🤖 asked the teacher AI',
        learned: (n) => '🎓 learned ' + n + ' answers',
        footer: 'School project. Answers come from AI and can be wrong.' }
};
const $ = (id) => document.getElementById(id);
const t = () => T[lang];

async function api(file, data) {
  const r = await fetch('api/' + file, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data || {}) });
  let body = {}; try { body = await r.json(); } catch (e) {}
  return { status: r.status, ...body };
}

// ---------- screen text ----------
function applyLang() {
  const x = t();
  document.documentElement.lang = lang; document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
  $('tAuth').textContent = x.auth; $('email').placeholder = x.email; $('password').placeholder = x.pass;
  $('loginBtn').textContent = x.login; $('registerBtn').textContent = x.register; $('logoutBtn').textContent = x.logout;
  $('tSources').textContent = x.sources; $('srcName').placeholder = x.name; $('srcText').placeholder = x.paste; $('addBtn').textContent = x.add; $('hint').textContent = x.hint;
  $('tChat').textContent = x.chat; $('q').placeholder = x.ph; $('sendBtn').textContent = x.send; $('langBtn').textContent = x.other; $('footer').textContent = x.footer;
  $('tasks').innerHTML = '';
  for (const k of ['summary', 'points', 'guide', 'quiz']) {
    const b = document.createElement('button'); b.className = 'light'; b.textContent = x[k]; b.onclick = () => ask('', k); $('tasks').append(b);
  }
  loadSources();
}

function bubble(cls, text) {
  const d = document.createElement('div'); d.className = 'msg ' + cls; d.textContent = text;
  $('chat').append(d); d.scrollIntoView({ block: 'nearest' }); return d;
}
function addRating(box, id, source) {
  const r = document.createElement('div'); r.className = 'rate';
  const tag = { engine: t().engineTag, learned: t().learnedTag, teacher: t().teacherTag }[source];
  if (tag) { const s = document.createElement('small'); s.textContent = tag + ' '; r.append(s); }
  for (const [icon, val] of [['👍', 1], ['👎', -1]]) {
    const b = document.createElement('button'); b.className = 'light'; b.textContent = icon;
    b.onclick = async () => { await api('feedback.php', { id, rating: val }); b.style.background = '#dff2e3'; }; r.append(b);
  }
  box.append(r);
}
function renderQuiz(quiz) {
  const box = document.createElement('div'); box.className = 'msg bot'; const picked = {};
  quiz.forEach((x, i) => {
    const q = document.createElement('div'); const h = document.createElement('strong'); h.textContent = (i + 1) + '. ' + x.q; q.append(h);
    x.options.forEach((o, j) => {
      const b = document.createElement('button'); b.className = 'opt'; b.textContent = o;
      b.onclick = () => { picked[i] = j; q.querySelectorAll('.opt').forEach((e) => e.classList.remove('picked')); b.classList.add('picked'); }; q.append(b);
    });
    box.append(q);
  });
  const check = document.createElement('button'); check.textContent = t().check;
  check.onclick = () => {
    let score = 0;
    quiz.forEach((x, i) => { const o = box.children[i].querySelectorAll('.opt'); o[x.answer].classList.add('right');
      if (picked[i] === x.answer) score++; else if (picked[i] !== undefined) o[picked[i]].classList.add('wrong'); });
    check.replaceWith(document.createTextNode(t().score + score + ' / ' + quiz.length));
  };
  box.append(check); $('chat').append(box); box.scrollIntoView({ block: 'nearest' });
}

// ---------- sources ----------
let learnedN = null;
function showCounter() {
  if (learnedN === null) return;
  $('learnedPill').hidden = false;
  $('learnedPill').textContent = t().learned(learnedN);
}
async function loadStats() {
  const r = await api('stats.php');
  if (typeof r.learned === 'number') { learnedN = r.learned; showCounter(); }
}

async function loadSources() {
  const r = await api('sources.php', { action: 'list' });
  if (r.status === 401) return;
  $('srcList').innerHTML = '';
  (r.sources || []).forEach((s) => {
    const row = document.createElement('div'); row.className = 'src';
    const label = document.createElement('span'); label.textContent = s.name + ' (' + s.chars + ')';
    const b = document.createElement('button'); b.className = 'light'; b.textContent = t().remove;
    b.onclick = async () => { await api('sources.php', { action: 'delete', id: Number(s.id) }); loadSources(); };
    row.append(label, b); $('srcList').append(row);
  });
}
async function addSource(name, text) { if (text.trim()) { await api('sources.php', { action: 'add', name, text }); loadSources(); } }

// ---------- chat ----------
async function ask(question, task) {
  if (busy) return;
  if (task === 'chat' && !question.trim()) return;
  busy = true;
  bubble('user', task === 'chat' ? question : t()[task]);
  const wait = bubble('bot', t().typing);
  const r = await api('chat.php', { question, task, lang });
  wait.remove();
  if (r.status !== 200 || r.error) bubble('bot', t().aiDown);
  else if (task === 'quiz' && r.quiz) renderQuiz(r.quiz);
  else { const box = bubble('bot', r.answer); addRating(box, r.id, r.source); }
  if (typeof r.learned === 'number') { learnedN = r.learned; showCounter(); }
  busy = false;
}

// ---------- login ----------
function show(user) {
  $('authBox').hidden = !!user; $('app').hidden = !user; $('logoutBtn').hidden = !user; $('who').textContent = user || '';
  if (user) { $('chat').innerHTML = ''; bubble('bot', t().hello); loadHistory(); loadSources(); loadStats(); }
}
async function loadHistory() {
  const r = await api('history.php');
  (r.messages || []).forEach((m) => { const box = bubble(m.role === 'user' ? 'user' : 'bot', m.content); if (m.role === 'assistant') addRating(box, m.id, m.source); });
}
async function auth(action) {
  const r = await api('auth.php', { action, email: $('email').value, password: $('password').value });
  if (r.ok) { $('authMsg').textContent = ''; show(r.email); return; }
  $('authMsg').textContent = r.error === 'exists' ? t().exists : r.error === 'bad_input' ? t().badInput : t().bad;
}

$('loginBtn').onclick = () => auth('login');
$('registerBtn').onclick = () => auth('register');
$('logoutBtn').onclick = async () => { await api('auth.php', { action: 'logout' }); show(null); };
$('addBtn').onclick = () => { addSource($('srcName').value, $('srcText').value); $('srcName').value = ''; $('srcText').value = ''; };
$('fileIn').onchange = (e) => {
  const f = e.target.files[0]; if (!f || /\.pdf$/i.test(f.name)) return;
  const reader = new FileReader(); reader.onload = () => addSource(f.name, String(reader.result)); reader.readAsText(f); e.target.value = '';
};
function submit() { const q = $('q').value.trim(); if (q) { $('q').value = ''; ask(q, 'chat'); } }
$('sendBtn').onclick = submit; $('q').onkeydown = (e) => { if (e.key === 'Enter') submit(); };
$('langBtn').onclick = () => { lang = lang === 'ar' ? 'en' : 'ar'; localStorage.setItem('lang', lang); applyLang(); };

applyLang();
api('auth.php', { action: 'me' }).then((r) => show(r.user || null));
