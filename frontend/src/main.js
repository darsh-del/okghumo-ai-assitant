// Agent Console SPA. Plain ES modules, hash router, no framework. All text goes through esc() (chat text is untrusted).
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c])
const $ = (s, r = document) => r.querySelector(s)
const app = $('#app')
let me = null

async function api(path, opt = {}) {
  const r = await fetch('/api' + path, { credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, ...opt, body: opt.body && JSON.stringify(opt.body) })
  if (r.status === 401 && path !== '/auth/login' && path !== '/me') { me = null; render(); throw new Error('signed out') }
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || `HTTP ${r.status}`)
  return r.status === 204 ? null : r.json()
}
const can = (p) => me?.perms.includes(p)
const pill = (s) => `<span class="pill ${esc(s)}"><i class="dot"></i>${esc(s)}</span>`
const ago = (iso) => { const m = Math.max(1, Math.round((Date.now() - new Date(iso)) / 60000)); return m < 60 ? `${m}m ago` : m < 1440 ? `${Math.round(m / 60)}h ago` : `${Math.round(m / 1440)}d ago` }
const inr = (n) => '₹' + Number(n).toLocaleString('en-IN')

// route -> [label, permission, renderer]. Nav is built from this, so hidden-by-role == not routable.
const ROUTES = {
  home: ['Home', 'home.view', pHome], 'agents': ['My agents', 'agents.view', pAgents], 'agents/knowledge': ['Knowledge', 'knowledge.view', pKnowledge],
  'agents/activity': ['Activity', 'activity.view', pActivity], inbox: ['Inbox', 'inbox.view', pInbox], campaigns: ['Campaigns', 'campaigns.view', pCampaigns],
  templates: ['Templates', 'templates.view', pTemplates], offers: ['Offers', 'offers.view', pOffers], results: ['Results', 'results.view', pResults], settings: ['Settings', 'settings.view', pSettings],
}
const I = { home: '▦', agents: '◉', inbox: '▢', campaigns: '◁', offers: '％', templates: '✦', results: '▥', settings: '⚙' }

function shell(route, body) {
  const nav = (r, label, icon = '') => can(ROUTES[r][1]) ? `<a href="#/${r}" class="${route === r ? 'on' : ''}">${icon && `<span>${icon}</span>`}${label}</a>` : ''
  const subs = ['agents', 'agents/knowledge', 'agents/activity'].map((r) => nav(r, ROUTES[r][0])).join('')
  app.innerHTML = `<div class="shell"><aside class="side">
    <div class="brand"><span class="logo">A</span>Agent Console</div>
    <button class="ask" id="askbtn">✧ &nbsp;Ask assistant</button>
    <nav class="nav">${nav('home', 'Home', I.home)}${can('agents.view') ? `<a href="#/agents" class="${route.startsWith('agents') ? 'on' : ''}"><span>${I.agents}</span>Agents</a><div class="sub">${subs}</div>` : ''}
      ${nav('inbox', 'Inbox', I.inbox)}${nav('campaigns', 'Campaigns', I.campaigns)}${nav('offers', 'Offers', I.offers)}${nav('templates', 'Templates', I.templates)}${nav('results', 'Results', I.results)}</nav>
    <div class="grow"></div><nav class="nav">${nav('settings', 'Settings', I.settings)}</nav>
    <div class="who" id="who"><span class="av">${esc((me.name || me.username).slice(0, 2).toUpperCase())}</span><div><b>${esc(me.name || me.username)}</b><small>${esc(me.is_super ? 'super admin' : me.role)}</small></div></div></aside>
    <div class="main"><div class="top"><h1>${route.startsWith('agents') && route !== 'agents' ? `<span class="crumb">Agents / </span>` : ''}${esc(ROUTES[route][0])}</h1>
      <button class="icon" id="theme" title="Theme">◐</button><button class="btn ghost" id="out">Sign out</button></div>
    <div class="page" id="page">${body}</div></div></div>`
  $('#askbtn').onclick = () => (location.hash = '#/home')
  $('#theme').onclick = () => { const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = t; localStorage.theme = t }
  $('#out').onclick = async () => { await api('/auth/logout', { method: 'POST' }); me = null; render() }
  $('#who').onclick = () => (location.hash = '#/settings')
}

async function render() {
  if (!me) { try { me = await api('/me') } catch { me = null } }
  if (!me) return loginPage()
  let route = location.hash.replace(/^#\//, '') || 'home'
  if (!ROUTES[route] || !can(ROUTES[route][1])) route = 'home'
  shell(route, '<p class="mute">Loading…</p>')
  try { await ROUTES[route][2]($('#page')) } catch (e) { $('#page').innerHTML = `<p class="err">${esc(e.message)}</p>` }
}

function loginPage() {
  app.innerHTML = `<div class="login"><div class="l"><form id="f"><div class="brand" style="padding:0"><span class="logo">A</span>Agent Console</div>
    <h1>Sign in</h1><p class="mute" style="margin:0">Chatbots and voice agents for Bucketlistt and Okghumo.</p>
    <div><label class="lbl">Email or username</label><input id="l" autocomplete="username" autofocus required></div>
    <div><label class="lbl">Password</label><input id="p" type="password" autocomplete="current-password" required></div>
    <div class="err" id="e"></div><button class="btn" style="padding:12px">Sign in</button></form></div>
    <div class="r"><div style="max-width:380px"><h2 style="font-size:26px;margin:0 0 10px">One place for every agent</h2><p class="mute">Watch conversations, check results, manage knowledge and see what your chat and voice agents are doing.</p></div></div></div>`
  $('#f').onsubmit = async (ev) => {
    ev.preventDefault()
    try { me = await api('/auth/login', { method: 'POST', body: { login: $('#l').value, password: $('#p').value } }); render() } catch (e) { $('#e').textContent = e.message }
  }
}

async function pHome(el) {
  const [s, sug] = await Promise.all([api('/stats?days=7'), api('/suggestions')])
  el.innerHTML = `<div class="home"><div class="row mute" style="justify-content:space-between"><span>● Workspace ready</span><span>${s.agents_live} of ${s.agents_total} agents live</span></div>
    <div class="hello"><div class="bot"></div><b>Assistant</b> <span class="pill">AI</span><div class="mute">Hello, ${esc(me.name || me.username)}</div></div>
    <form class="composer" id="ask"><input id="q" placeholder="Ask about conversations, hand-offs, cost…" maxlength="500"><button class="btn" style="border-radius:50%;width:40px;height:40px;padding:0">↑</button></form>
    <div id="ans" class="card" style="display:none;margin-top:14px"></div>
    <div class="chips">${['How many hand-offs this week?', 'What did agents cost?', 'Which agents are live?'].map((q) => `<span class="chip">${q}</span>`).join('')}</div>
    <div class="row between"><h2 style="margin:0">Suggested</h2></div><div style="margin-top:12px">${sug.map((x) => `<div class="sug"><div><b>${esc(x.title)}</b><div class="mute">${esc(x.detail)}</div></div><a class="btn ghost" href="#/${esc(x.to)}">${esc(x.cta)}</a></div>`).join('')}</div></div>`
  const go = async (q) => { try { const r = await api('/ask', { method: 'POST', body: { q } }); $('#ans').style.display = ''; $('#ans').textContent = r.reply } catch (e) { $('#ans').style.display = ''; $('#ans').textContent = e.message } }
  $('#ask').onsubmit = (e) => { e.preventDefault(); const q = $('#q').value.trim(); if (q) go(q) }
  el.querySelectorAll('.chip').forEach((c) => (c.onclick = () => { $('#q').value = c.textContent; go(c.textContent) }))
}

const rangeBar = (cur) => `<div class="seg" id="rng">${[[1, 'Today'], [7, '7 days'], [30, '30 days']].map(([d, l]) => `<button data-d="${d}" class="${d === cur ? 'on' : ''}">${l}</button>`).join('')}</div>`
async function pAgents(el, days = 7) {
  const [s, agents] = await Promise.all([api(`/stats?days=${days}`), api('/agents')])
  const k = (v, l) => `<div class="kpi"><b>${v}</b><span>${l}</span></div>`
  el.innerHTML = `<div class="row between"><div class="row"><span class="mute">Numbers you track</span>${rangeBar(days)}</div></div>
    <div class="kpis">${k(`${s.agents_live} of ${s.agents_total}`, 'Agents live')}${k(s.conversations, 'Conversations')}${k(s.handled_pct == null ? '—' : s.handled_pct + '%', 'Handled without a person')}${k(inr(s.cost), 'Cost')}${k(s.handoffs, 'Passed to a person')}${k(s.first_reply_s == null ? '—' : s.first_reply_s + 's', 'Time to first reply')}</div>
    <div class="grid">${agents.map((a) => `<div class="card"><div class="row"><span class="av" style="width:48px;height:48px">${a.kind === 'voice' ? '☎' : '✦'}</span><div><b style="font-size:17px">${esc(a.name)}</b><div class="row"><span class="pill">${esc(a.company)}</span>${a.channels.map((c) => `<span class="pill">${esc(c)}</span>`).join('')}</div></div></div>
      <p class="mute">${esc(a.description)}</p><hr style="border:0;border-top:1px solid var(--line)"><div class="mute">Last 7 days</div><b style="font-size:24px">${a.chats_7d}</b> <span class="mute">chats</span>
      <div class="mute">Next: ${esc(a.next)} →</div><div class="row between" style="margin-top:12px">${pill(a.status)}<a class="btn ghost" href="#/inbox">View chats</a></div></div>`).join('')}</div>`
  $('#rng').onclick = (e) => e.target.dataset.d && pAgents(el, +e.target.dataset.d)
}

const table = (head, rows) => `<div class="card" style="padding:0;overflow:auto"><table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows || `<tr><td colspan="${head.length}" class="mute" style="padding:28px;text-align:center">Nothing here yet.</td></tr>`}</table></div>`
async function pKnowledge(el) {
  const k = await api('/knowledge')
  el.innerHTML = table(['Source', 'Agent', 'Type', 'Size', 'Updated', 'Status'], k.map((r) => `<tr><td><b>${esc(r.title)}</b></td><td>${esc(r.agent)}</td><td>${esc(r.type)}</td><td>${esc(r.size)}</td><td>${esc(r.updated)}</td><td>${pill(r.status)}</td></tr>`).join(''))
}
async function pActivity(el) {
  const a = await api('/activity')
  el.innerHTML = table(['When', 'Who', 'What happened'], a.map((r) => `<tr><td class="mute">${ago(r.at)}</td><td>${esc(r.actor)}</td><td>${esc(r.event)}</td></tr>`).join(''))
}
async function pCampaigns(el) {
  const c = await api('/campaigns')
  el.innerHTML = table(['Campaign', 'Agent', 'Channel', 'Audience', 'Sent', 'Replied', 'Status'], c.map((r) => `<tr><td><b>${esc(r.name)}</b></td><td>${esc(r.agent)}</td><td>${esc(r.channel)}</td><td>${esc(r.audience)}</td><td>${r.sent}</td><td>${r.replied}</td><td>${pill(r.status)}</td></tr>`).join(''))
}
async function pTemplates(el) {
  const t = await api('/templates')
  el.innerHTML = table(['Template', 'Channel', 'Category', 'Message', 'Status'], t.map((r) => `<tr><td><b>${esc(r.name)}</b></td><td>${esc(r.channel)}</td><td>${esc(r.category)}</td><td class="mute">${esc(r.body)}</td><td>${pill(r.status)}</td></tr>`).join(''))
}

async function pInbox(el, agent = '', status = '', open = '') {
  const [list, agents] = await Promise.all([api(`/conversations?agent=${agent}&status=${status}`), api('/agents')])
  const sel = (id, opts, v) => `<select id="${id}" style="width:auto"><option value="">${id === 'fa' ? 'All agents' : 'All statuses'}</option>${opts.map(([a, b]) => `<option value="${esc(a)}" ${a === v ? 'selected' : ''}>${esc(b)}</option>`).join('')}</select>`
  el.innerHTML = `<div class="row" style="margin-bottom:14px">${sel('fa', agents.map((a) => [a.id, a.name]), agent)}${sel('fs', ['open', 'resolved', 'handoff'].map((s) => [s, s]), status)}</div>
    <div class="thread"><div class="card" style="padding:0;max-height:70vh;overflow:auto">${list.map((c) => `<div class="sug click" data-id="${c.id}" style="border:0;border-bottom:1px solid var(--line);border-radius:0;margin:0;cursor:pointer;${c.id === open ? 'background:var(--hover)' : ''}"><div><b>${esc(c.customer)}</b> <span class="mute">· ${esc(c.channel)} · ${ago(c.started)}</span><div class="mute">${esc(c.preview)}</div></div>${pill(c.status)}</div>`).join('') || '<p class="mute" style="padding:16px">No conversations.</p>'}</div>
    <div class="card" id="conv"><p class="mute">Select a conversation.</p></div></div>`
  $('#fa').onchange = () => pInbox(el, $('#fa').value, $('#fs').value)
  $('#fs').onchange = () => pInbox(el, $('#fa').value, $('#fs').value)
  const show = async (id) => {
    const c = await api('/conversations/' + id)
    $('#conv').innerHTML = `<div class="row between"><b>${esc(c.customer)} · ${esc(c.agent)}</b>${pill(c.status)}</div><div class="mute">${esc(c.channel)} · ${ago(c.started)} · cost ${inr(Math.round(c.cost * 83))}</div>${c.messages.map((m) => `<div class="msg ${m.role}">${esc(m.text)}</div>`).join('')}`
  }
  el.querySelectorAll('[data-id]').forEach((n) => (n.onclick = () => show(n.dataset.id)))
  if (open) show(open)
}

async function pResults(el, days = 30) {
  const r = await api(`/results?days=${days}`)
  const max = Math.max(1, ...r.series.map((d) => d.conversations))
  const list = (o) => Object.entries(o).map(([k, v]) => `<div class="row between" style="padding:6px 0"><span>${esc(k)}</span><b>${v}</b></div>`).join('')
  el.innerHTML = `<div class="row between"><span class="mute">Conversations per day</span>${rangeBar(days)}</div>
    <div class="card" style="margin:14px 0">${r.series.length ? '' : '<p class="mute">No conversations recorded yet.</p>'}<div class="bars">${r.series.map((d) => `<i title="${d.date}: ${d.conversations}" style="height:${(d.conversations / max) * 100}%"></i>`).join('')}</div></div>
    <div class="grid"><div class="card"><b>By agent</b>${list(r.by_agent)}</div><div class="card"><b>By channel</b>${list(r.by_channel) || '<p class="mute">No data yet.</p>'}</div><div class="card"><b>Satisfaction</b><div style="font-size:32px;font-weight:600">${r.csat == null ? '—' : r.csat + ' / 5'}</div></div>
    <div class="card"><b>Top questions</b>${r.top_questions.length ? '' : '<p class="mute">No data yet.</p>'}${r.top_questions.map((q) => `<div class="row between" style="padding:6px 0"><span>${esc(q.q)}</span><b>${q.n}</b></div>`).join('')}</div></div>`
  $('#rng').onclick = (e) => e.target.dataset.d && pResults(el, +e.target.dataset.d)
}

async function pSettings(el) {
  el.innerHTML = `<div class="card" style="max-width:520px"><b>Your account</b><p class="mute">${esc(me.email)} · ${esc(me.username)} · ${esc(me.is_super ? 'super admin' : me.role)}</p></div>`
  if (!can('users.manage')) return
  const users = await api('/users')
  el.insertAdjacentHTML('beforeend', `<h2>People</h2>${table(['Name', 'Email', 'Username', 'Role', 'Status', ''], users.map((u) => `<tr><td>${esc(u.name || '—')}</td><td>${esc(u.email)}</td><td>${esc(u.username)}</td><td>${u.is_super ? 'super admin' : `<select data-role="${u.id}" style="width:auto">${['admin', 'user'].map((r) => `<option ${r === u.role ? 'selected' : ''}>${r}</option>`).join('')}</select>`}</td><td>${pill(u.active ? 'live' : 'draft').replace('live', 'active').replace('draft', 'disabled')}</td><td>${u.is_super ? '' : `<button class="btn ghost" data-act="${u.id}" data-on="${u.active}">${u.active ? 'Disable' : 'Enable'}</button>`}</td></tr>`).join(''))}
    <h2>Add a person</h2><form class="card row" id="nu" style="max-width:900px"><input name="name" placeholder="Name" style="width:150px"><input name="email" type="email" placeholder="Email" required style="width:200px"><input name="username" placeholder="Username" required style="width:150px"><input name="password" type="password" placeholder="Password (10+ chars)" minlength="10" required style="width:200px"><select name="role" style="width:auto"><option>user</option><option>admin</option></select><button class="btn">Add</button><span class="err" id="ne"></span></form>`)
  el.onchange = async (e) => { if (e.target.dataset.role) { await api('/users/' + e.target.dataset.role, { method: 'PATCH', body: { role: e.target.value } }).catch((x) => alert(x.message)); pSettings(el) } }
  el.onclick = async (e) => { const id = e.target.dataset.act; if (id) { await api('/users/' + id, { method: 'PATCH', body: { active: e.target.dataset.on !== 'true' } }).catch((x) => alert(x.message)); pSettings(el) } }
  $('#nu').onsubmit = async (e) => { e.preventDefault(); try { await api('/users', { method: 'POST', body: Object.fromEntries(new FormData(e.target)) }); pSettings(el) } catch (x) { $('#ne').textContent = x.message } }
}


async function pOffers(el) {
  const offers = await api('/offers')
  const adm = can('offers.manage')
  el.innerHTML = `${table(['Offer', 'Code', 'Discount', 'Valid until', 'Status', ''], offers.map((o) => `<tr><td><b>${esc(o.title)}</b><div class="mute">${esc(o.description)}</div></td><td>${esc(o.code || '—')}</td><td>${esc(o.discount || '—')}</td><td>${esc(o.valid_until || 'No end date')}</td><td>${pill(o.active ? 'live' : 'draft').replace('live', 'active').replace('draft', 'paused')}</td><td>${adm ? `<button class="btn ghost" data-tog="${o.id}" data-on="${o.active}">${o.active ? 'Pause' : 'Activate'}</button> <button class="btn ghost" data-del="${o.id}">Delete</button>` : ''}</td></tr>`).join(''))}
    ${adm ? `<h2>Add an offer</h2><form class="card row" id="no" style="max-width:980px"><input name="title" placeholder="Title" required style="width:200px"><input name="description" placeholder="Description" style="width:260px"><input name="code" placeholder="Code" style="width:110px"><input name="discount" placeholder="e.g. 10%" style="width:110px"><input name="valid_until" type="date" style="width:150px"><button class="btn">Add</button><span class="err" id="oe"></span></form>` : ''}`
  el.onclick = async (e) => {
    const t = e.target.dataset
    try {
      if (t.tog) await api('/offers/' + t.tog, { method: 'PATCH', body: { active: t.on !== 'true' } })
      else if (t.del && confirm('Delete this offer?')) await api('/offers/' + t.del, { method: 'DELETE' })
      else return
      pOffers(el)
    } catch (x) { alert(x.message) }
  }
  if (adm) $('#no').onsubmit = async (e) => { e.preventDefault(); try { await api('/offers', { method: 'POST', body: Object.fromEntries(new FormData(e.target)) }); pOffers(el) } catch (x) { $('#oe').textContent = x.message } }
}

addEventListener('hashchange', render)
render()
