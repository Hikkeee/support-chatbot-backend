const $ = (id) => document.getElementById(id);
let token = sessionStorage.getItem('chat_token');
let sessionId = Number(sessionStorage.getItem('chat_session')) || null;
let busy = false;
const showError = (text = '') => { $('error').textContent = text; $('error').hidden = !text; };
async function api(url, options = {}) {
  const headers = { ...options.headers };
  if (options.body) headers['Content-Type'] = 'application/json';
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(url, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Проверьте введённые данные.');
  return data;
}
function add(role, text) { const el = document.createElement('div'); el.className = `bubble ${role}`; el.textContent = text; $('history').append(el); $('history').scrollTop = $('history').scrollHeight; }
function setBusy(value) { busy = value; $('send').disabled = value; $('message').disabled = value; $('new-session').disabled = value; $('typing').hidden = !value; }
function logout() { token = null; sessionId = null; sessionStorage.removeItem('chat_token'); sessionStorage.removeItem('chat_session'); $('auth').hidden = false; $('chat').hidden = true; $('history').replaceChildren(); }
async function newSession() { const data = await api('/chat/session', { method:'POST' }); sessionId = data.id; sessionStorage.setItem('chat_session', String(sessionId)); $('history').replaceChildren(); add('bot','Здравствуйте! Спросите меня о доставке, оплате или возврате.'); }
async function openChat() { $('auth').hidden = true; $('chat').hidden = false; if (!sessionId) { await newSession(); return; } try { const messages = await api(`/chat/history/${sessionId}`); $('history').replaceChildren(); if (!messages.length) add('bot','Здравствуйте! Спросите меня о доставке, оплате или возврате.'); for (const m of messages) add(m.sender,m.text); } catch { await newSession(); } }
async function authenticate(register) { showError(); const form = $('auth-form'); if (!form.reportValidity()) return; const body = JSON.stringify({ username:$('username').value, password:$('password').value }); try { if (register) await api('/auth/register',{method:'POST',body}); const data = await api('/auth/login',{method:'POST',body}); token = data.access_token; sessionStorage.setItem('chat_token',token); sessionId = null; sessionStorage.removeItem('chat_session'); $('password').value = ''; await openChat(); } catch(e) { showError(e.message); } }
$('auth-form').addEventListener('submit',e=>{ e.preventDefault(); authenticate(false); });
$('register').addEventListener('click',()=>authenticate(true));
$('logout').addEventListener('click',()=>{ logout(); showError(); });
$('new-session').addEventListener('click',async()=>{ try { showError(); await newSession(); } catch(e) { showError(e.message); } });
$('chat-form').addEventListener('submit',async e=>{ e.preventDefault(); if(busy)return; const text=$('message').value.trim(); if(!text){showError('Введите сообщение.');return;} showError(); $('message').value=''; add('user',text); setBusy(true); try { const [data] = await Promise.all([api('/chat/message',{method:'POST',body:JSON.stringify({session_id:sessionId,text})}),new Promise(resolve=>setTimeout(resolve,700))]); add('bot',data.reply); } catch(err){ showError(err.message || 'Ошибка соединения.'); $('message').value=text; } finally {setBusy(false);$('message').focus();} });
if(token) openChat().catch(()=>{logout();showError('Войдите снова.');});
