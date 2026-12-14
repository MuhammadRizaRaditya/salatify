/* SALATIFY — Shared UI helpers */
import { getToken, getUser, removeToken, setUser } from './api.js';

// Terapkan tema gelap yang dipilih di Pengaturan, di semua halaman.
// Modul dijalankan setelah DOM siap, jadi document.body sudah tersedia.
if(localStorage.getItem('salatify_tema') === 'gelap'){
  document.body.classList.add('dark');
}

export function toast(msg, type='success'){
  let el = document.getElementById('salatify-toast');
  if(!el){
    el = document.createElement('div');
    el.id = 'salatify-toast';
    el.className = 'toast';
    document.body.appendChild(el);
  }
  el.innerHTML = `<div class="icon">${type==='success'?'✓':'!'}</div><div>${escapeHtml(msg)}</div>`;
  el.classList.toggle('error', type !== 'success');
  el.classList.add('show');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(()=>{ el.classList.remove('show'); }, type === 'success' ? 3000 : 4500);
}

const EYE = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>';
const EYE_OFF = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.06M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><path d="M18.5 5.5a18.45 18.45 0 0 1 3.52 3.52M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><line x1="1" y1="1" x2="23" y2="23"></line></svg>';

export function setupPasswordToggles(){
  document.querySelectorAll('.password-field').forEach((wrap)=>{
    const input = wrap.querySelector('input');
    const btn = wrap.querySelector('.password-toggle');
    if(!input || !btn || wrap.dataset.ready) return;
    wrap.dataset.ready = '1';
    const render=(show)=>{
      btn.innerHTML = show ? EYE_OFF : EYE;
      btn.setAttribute('aria-pressed', String(show));
      btn.setAttribute('aria-label', show ? 'Sembunyikan password' : 'Tampilkan password');
      btn.title = show ? 'Sembunyikan password' : 'Tampilkan password';
      input.type = show ? 'text' : 'password';
    };
    btn.addEventListener('click',()=>{
      const show = input.type !== 'text';
      render(show);
      input.focus();
    });
    render(false);
  });
}

export function escapeHtml(s){ return String(s).replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":"&#39;"}[c])); }

export function formatTimeISO(s){
  if(!s) return '--:--';
  try{ return s.substring(11,16); }catch{ return s; }
}

export function formatDateID(d){
  const opts={weekday:'long',year:'numeric',month:'long',day:'numeric'};
  return new Date(d).toLocaleDateString('id-ID', opts);
}

export function countdownTo(hhmm){
  const now = new Date();
  const [h,m] = hhmm.split(':').map(Number);
  const target = new Date(now); target.setHours(h,m,0,0);
  if(target <= now) return null; // sudah lewat hari ini, jangan geser ke besok
  const sec = Math.max(0, Math.floor((target-now)/1000));
  const hh = Math.floor(sec/3600); const mm = Math.floor((sec%3600)/60); const ss = sec%60;
  return (hh>0?hh+':':'')+String(mm).padStart(2,'0')+':'+String(ss).padStart(2,'0');
}

export function updateCountdown(el, waktu){
  if(!el || !waktu) return;
  const cd = countdownTo(waktu);
  el.textContent = cd === null ? '--:--' : cd;
}

export function formatCountdown(seconds){
  if(seconds === null || seconds === undefined || seconds < 0) return '--:--';
  const sec = Math.max(0, Math.floor(seconds));
  const hh = Math.floor(sec/3600); const mm = Math.floor((sec%3600)/60); const ss = sec%60;
  return (hh>0?hh+':':'')+String(mm).padStart(2,'0')+':'+String(ss).padStart(2,'0');
}

export function setupNavbar(){
  const user = getUser();
  const links = document.querySelectorAll('.nav-links a');
  const guestBadge = document.getElementById('guest-badge');
  if(user && user.is_guest && guestBadge) guestBadge.style.display='inline-flex';
  // highlight active
  const path = window.location.pathname;
  links.forEach(a=>{
    if(path.includes(a.getAttribute('href'))) a.classList.add('active');
  });
}

export function setupAuthLinks(){
  const user = getUser();
  const authed = document.querySelectorAll('.auth-required');
  const guestOnly = document.querySelectorAll('.guest-only');
  const hasToken = !!getToken();
  authed.forEach(el=> el.style.display = hasToken ? '' : 'none');
  guestOnly.forEach(el=> el.style.display = hasToken && !user.is_guest ? '' : 'none');
  const logoutBtn = document.getElementById('btn-logout');
  if(logoutBtn){
    logoutBtn.onclick = (e)=>{
      e.preventDefault();
      removeToken();
      toast('Berhasil keluar');
      window.location.href = '/web/index.html';
    };
  }
}

export function setupUserMenu(){
  const btn = document.getElementById('btn-user');
  const menu = document.getElementById('menu-user');
  const avatar = document.getElementById('user-avatar');
  const elNama = document.getElementById('menu-user-nama');
  const elEmail = document.getElementById('menu-user-email');
  if(!btn) return;
  const user = getUser();
  const hasName = user && (user.username || user.email);
  if(avatar){
    if(hasName && user.username){
      avatar.innerHTML = '';
      avatar.textContent = String(user.username).charAt(0).toUpperCase();
    } else {
      avatar.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>';
    }
  }
  if(elNama && elEmail){
    if(user && user.username){ elNama.textContent = user.username; elNama.style.display = ''; } else { elNama.style.display = 'none'; }
    if(user && user.email){ elEmail.textContent = user.email; elEmail.style.display = ''; } else { elEmail.style.display = 'none'; }
    if(!hasName){
      toast('Data nama/email tidak tersedia, menampilkan ikon profil','error');
      console.log('[salatify] data pengguna (nama/email) tidak tersedia');
    }
  }
  let opened=false;
  const close=()=>{ menu.style.display='none'; btn.setAttribute('aria-expanded','false'); opened=false; };
  const open=()=>{ menu.style.display='flex'; btn.setAttribute('aria-expanded','true'); opened=true; };
  btn.onclick=(e)=>{ e.preventDefault(); e.stopPropagation(); opened?close():open(); };
  document.addEventListener('click',(e)=>{ if(opened && !btn.contains(e.target) && !menu.contains(e.target)) close(); });
  document.addEventListener('keydown',(e)=>{ if(e.key==='Escape'&&opened) close(); });
}

export function setupKembaliDashboard(){
  const btn = document.getElementById('btn-kembali');
  if(btn){
    btn.onclick = (e)=>{
      e.preventDefault();
      window.location.href = '/web/dashboard.html';
    };
  }
}

export function requireAuth(){
  if(!getToken()){
    window.location.href = '/web/login.html';
    return false;
  }
  return true;
}

// PWA service worker registration
setupPasswordToggles();
if('serviceWorker' in navigator){
  navigator.serviceWorker.register('/sw.js').catch(()=>{});
}
