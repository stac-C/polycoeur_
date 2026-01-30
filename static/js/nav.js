// Navigation JS: mobile menu toggle, notifications polling and dropdown
document.addEventListener('DOMContentLoaded', function(){
  const hamburger = document.querySelector('.hamburger');
  const mobileMenu = document.querySelector('.mobile-menu');
  const notifBtn = document.querySelector('#navNotificationsBtn');
  const notifDropdown = document.querySelector('#navNotificationsDropdown');
  const notifBadge = document.querySelector('.badge-notification');

  // Keep a CSS variable with the nav height so CSS can position dependent elements
  function setNavOffset(){
    const nav = document.querySelector('.main-nav');
    if(!nav) return;
    const h = Math.ceil(nav.getBoundingClientRect().height);
    document.documentElement.style.setProperty('--nav-offset', h + 'px');
  }

  if(hamburger && mobileMenu){
    // initialize aria
    hamburger.setAttribute('aria-expanded', 'false');
    mobileMenu.setAttribute('aria-hidden', 'true');

    hamburger.addEventListener('click', function(e){
      e.preventDefault();
      const isOpen = mobileMenu.classList.contains('open');
      if(isOpen){
        mobileMenu.classList.remove('open');
        hamburger.setAttribute('aria-expanded', 'false');
        mobileMenu.setAttribute('aria-hidden', 'true');
        // animate hamburger -> closed
        hamburger.classList.remove('open');
        // restore scrolling
        document.body.style.overflow = '';
      } else {
        mobileMenu.classList.add('open');
        hamburger.setAttribute('aria-expanded', 'true');
        mobileMenu.setAttribute('aria-hidden', 'false');
        // animate hamburger -> X
        hamburger.classList.add('open');
        // prevent background scroll when menu open
        document.body.style.overflow = 'hidden';
        // focus first link for accessibility; prefer the login button for guests
        // so keyboard users can quickly sign in.
        let firstLink = mobileMenu.querySelector('a.btn-login');
        if(!firstLink) firstLink = mobileMenu.querySelector('a');
        if(firstLink){
          try{ firstLink.focus(); }catch(e){/* silent */}
        }
      }
    });

    // click outside to close
    document.addEventListener('click', function(e){
      if(mobileMenu.classList.contains('open') && !mobileMenu.contains(e.target) && !hamburger.contains(e.target)){
        mobileMenu.classList.remove('open');
        hamburger.setAttribute('aria-expanded', 'false');
        mobileMenu.setAttribute('aria-hidden', 'true');
        hamburger.classList.remove('open');
      }
    });

    // close on ESC
    document.addEventListener('keydown', function(e){
      if(e.key === 'Escape' || e.key === 'Esc'){
        if(mobileMenu.classList.contains('open')){
          mobileMenu.classList.remove('open');
          hamburger.setAttribute('aria-expanded', 'false');
          mobileMenu.setAttribute('aria-hidden', 'true');
          hamburger.classList.remove('open');
          hamburger.focus();
        }
      }
    });
  }

  // notifications dropdown toggle
  if(notifBtn && notifDropdown){
    notifBtn.addEventListener('click', function(e){
      e.preventDefault();
      const show = notifDropdown.style.display === 'block';
      notifDropdown.style.display = show ? 'none' : 'block';
      notifBtn.setAttribute('aria-expanded', show ? 'false' : 'true');
      notifDropdown.setAttribute('aria-hidden', show ? 'true' : 'false');
      if(!show){ loadNotifications(); }
    });
    document.addEventListener('click', function(e){
      if(!notifDropdown.contains(e.target) && !notifBtn.contains(e.target)){
        notifDropdown.style.display = 'none';
        notifBtn.setAttribute('aria-expanded', 'false');
        notifDropdown.setAttribute('aria-hidden', 'true');
      }
    });
  }

  // load notifications via AJAX
  function loadNotifications(){
    fetch('/articles/notifications/unread-count/')
      .then(r => r.json())
      .then(data => {
        if(notifBadge){
          if(data.unread && data.unread > 0){ notifBadge.textContent = data.unread; notifBadge.style.display = 'inline-block'; }
          else { notifBadge.style.display = 'none'; }
        }
        if(notifDropdown){
          const list = document.createElement('div');
          list.className = 'notifications-list';
          if(data.recent && data.recent.length){
            data.recent.forEach(n => {
              const item = document.createElement('div');
              item.className = 'item' + (n.read ? '' : ' unread');
              // message + meta
              const msg = document.createElement('div'); msg.className = 'msg'; msg.textContent = n.message;
              const meta = document.createElement('div'); meta.className = 'meta'; meta.textContent = new Date(n.created_at).toLocaleString();
              item.appendChild(msg); item.appendChild(meta);
              // mark-as-read button for unread
              if(!n.read){
                const btn = document.createElement('button');
                btn.className = 'mark-read-btn';
                btn.setAttribute('data-id', n.id);
                btn.type = 'button';
                btn.textContent = 'Marquer comme lu';
                item.appendChild(btn);
              }
              list.appendChild(item);
            });
          } else {
            const empty = document.createElement('div'); empty.className='empty'; empty.textContent = 'Aucune notification'; list.appendChild(empty);
          }
          // replace content
          notifDropdown.innerHTML = '';
          const container = document.createElement('div'); container.appendChild(list);
          const footer = document.createElement('div'); footer.className='notifications-footer'; footer.innerHTML = '<a href="/articles/notifications/">Afficher toutes les notifications</a><button class="mark-all-btn" type="button">Marquer tout lu</button>';
          notifDropdown.appendChild(container); notifDropdown.appendChild(footer);
        }
      })
      .catch(err => console.error('Erreur notifications:', err));
  }

  // CSRF helper (Django)
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        // Does this cookie string begin with the name we want?
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }

  // Update badge display based on numeric value
  function updateBadge(count){
    if(!notifBadge) return;
    if(typeof count === 'number' && count > 0){ notifBadge.style.display='inline-block'; notifBadge.textContent = count; }
    else { notifBadge.style.display='none'; }
  }

  // handle clicks inside dropdown for mark-as-read and mark-all
  if(notifDropdown){
    notifDropdown.addEventListener('click', function(e){
      const target = e.target;
      if(target.classList.contains('mark-read-btn')){
        const id = target.getAttribute('data-id');
        if(!id) return;
        // optimistic UI: disable button
        target.disabled = true; target.textContent = '...';
        fetch(`/articles/notifications/mark-read/${id}/`, {
          method: 'POST',
          headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Accept': 'application/json',
          }
        }).then(r=>{
          if(r.ok) return r.json();
          throw new Error('Network response not ok');
        }).then(json=>{
          if(json.status === 'success'){
            // mark item visually
            const item = target.closest('.item'); if(item) item.classList.remove('unread');
            // decrement badge
            const current = parseInt(notifBadge.textContent || '0', 10) || 0; const next = Math.max(0, current-1);
            updateBadge(next);
            // remove the button
            target.remove();
          } else {
            target.disabled = false; target.textContent = 'Marquer comme lu';
          }
        }).catch(err=>{
          console.error('Erreur marque lu:', err);
          target.disabled = false; target.textContent = 'Marquer comme lu';
        });
      }
      if(target.classList.contains('mark-all-btn')){
        // disable button
        target.disabled = true; target.textContent = '...';
        fetch(`/articles/notifications/mark-all-read/`, {
          method: 'POST',
          headers: { 'X-CSRFToken': getCookie('csrftoken'), 'Accept': 'application/json' }
        }).then(r=>{ if(r.ok) return r.json(); throw new Error('Network response not ok'); }).then(json=>{
          if(json.status === 'success'){
            // remove unread class from all
            const items = notifDropdown.querySelectorAll('.item.unread'); items.forEach(it=>it.classList.remove('unread'));
            updateBadge(0);
            // remove any remaining buttons
            const btns = notifDropdown.querySelectorAll('.mark-read-btn'); btns.forEach(b=>b.remove());
            target.remove();
          } else { target.disabled=false; target.textContent='Marquer tout lu'; }
        }).catch(err=>{ console.error('Erreur mark all:', err); target.disabled=false; target.textContent='Marquer tout lu'; });
      }
    });
  }

  // Utility: close mobile menu + notifications on link click
  function closeAllMenus(){
    if(mobileMenu && mobileMenu.classList.contains('open')){
      mobileMenu.classList.remove('open');
      hamburger.setAttribute('aria-expanded', 'false');
      mobileMenu.setAttribute('aria-hidden', 'true');
    }
    if(notifDropdown && notifDropdown.style.display === 'block'){
      notifDropdown.style.display = 'none';
    }
    // restore body scroll
    document.body.style.overflow = '';
  }

  // Populate mobile menu dynamically with links from desktop nav
  function populateMobileMenu(){
    if(!mobileMenu) return;
    // Clear existing except static items
    mobileMenu.innerHTML = '';
    // collect left nav links
    const leftLinks = document.querySelectorAll('.nav-left a');
    leftLinks.forEach(a => {
      const item = document.createElement('a');
      item.href = a.href;
      item.textContent = a.textContent;
      // preserve classes from desktop links so mobile styling can match
      if(a.className) item.className = a.className;
      mobileMenu.appendChild(item);
    });
    // If guest-links exist (user not authenticated), ensure a prominent
    // login button appears at the top of the mobile menu. This replaces the
    // default behavior where only 'Accueil' and 'Articles' were visible.
    try{
      const guestLinksEl = document.querySelector('.guest-links');
      const userProfileEl = document.querySelector('.user-profile');
      if(guestLinksEl && !userProfileEl){
        const hasLogin = Array.from(mobileMenu.querySelectorAll('a')).some(a => /se connecter|login/i.test(a.textContent));
        if(!hasLogin){
          const guestLogin = guestLinksEl.querySelector('a.btn-login') || guestLinksEl.querySelector('a[href*="login"]');
          // const loginAnchor = document.createElement('a');
          if(guestLogin){
            // loginAnchor.href = guestLogin.href;
            // loginAnchor.className = guestLogin.className || 'btn-login';
            // loginAnchor.textContent = guestLogin.textContent || 'Se connecter';
          } else {
            loginAnchor.href = '/accounts/login/';
            loginAnchor.className = 'btn-login';
            loginAnchor.textContent = 'Se connecter';
          }
          // insert at top
          mobileMenu.insertBefore(loginAnchor, mobileMenu.firstChild);
        }
      }
    }catch(e){ /* fail silently */ }
    // divider
    const hr = document.createElement('hr'); hr.style.border='0'; hr.style.borderTop='1px solid #eee'; hr.style.margin='0.5rem 0'; mobileMenu.appendChild(hr);
    // user menu links
    // include guest links so unauthenticated users see login/signup in mobile menu
    const userLinks = document.querySelectorAll('.user-menu a, .user-menu span, .guest-links a');
    userLinks.forEach(el => {
      if(el.tagName.toLowerCase() === 'a'){
        // Special case: notification link - strip emoji and show plain label + badge
        if(el.classList && el.classList.contains('notification-link') || el.id === 'navNotificationsBtn'){
          const item = document.createElement('a');
          item.href = '/articles/notifications/';
          item.textContent = 'Notifications';
          // copy badge count if present
          const badge = el.querySelector('.badge-notification');
          if(badge && badge.textContent.trim()){
            const b = document.createElement('span');
            b.className = 'badge-notification';
            b.textContent = badge.textContent.trim();
            b.style.marginLeft = '8px';
            item.appendChild(b);
          }
          mobileMenu.appendChild(item);
        } else {
          const item = document.createElement('a');
          item.href = el.href;
          // preserve classes (e.g. btn-login) so mobile styling is applied
          if(el.className) item.className = el.className;
          // strip emojis from link text (remove common emoji characters)
          const text = el.textContent.replace(/[\u{1F300}-\u{1F6FF}\u{1F900}-\u{1F9FF}\u{1F1E6}-\u{1F1FF}\u{2600}-\u{26FF}\u{2700}-\u{27BF}]/gu, '').trim();
          item.textContent = text || el.textContent;
          mobileMenu.appendChild(item);
        }
      } else if(el.tagName.toLowerCase() === 'span'){
        const span = document.createElement('div'); span.textContent = el.textContent; span.style.padding='0.5rem 0.75rem'; span.style.color='#333'; mobileMenu.appendChild(span);
      }
    });
    // Do not add a global "Notifications" link in the mobile menu — mobile
    // notifications are intentionally disabled here to avoid duplication.
    // small padding
    mobileMenu.style.padding = '0.5rem';

    // Auto-close menu on link click
    const links = mobileMenu.querySelectorAll('a');
    links.forEach(link => {
      link.addEventListener('click', closeAllMenus);
    });
  }

  // initial populate and on resize
  populateMobileMenu();
  // set nav offset initially and on resize (debounced)
  setNavOffset();
  let _resizeTimer = null;
  window.addEventListener('resize', function(){
    clearTimeout(_resizeTimer);
    _resizeTimer = setTimeout(function(){
      setNavOffset();
      if(window.innerWidth <= 768) populateMobileMenu();
    }, 120);
  });

  // poll unread count every 30s
  // Try WebSocket first; if not possible, fallback to polling every 30s.
  function startPolling(){
    return setInterval(function(){ fetch('/articles/notifications/unread-count/').then(r=>r.json()).then(d=>{ if(notifBadge){ if(d.unread>0){ notifBadge.style.display='inline-block'; notifBadge.textContent=d.unread } else { notifBadge.style.display='none' } } }).catch(()=>{}); }, 30000);
  }

  let pollHandle = null;
  function startWebSocket(){
    if(!window.WebSocket) return false;
    const scheme = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const wsUrl = scheme + '://' + window.location.host + '/ws/notifications/';
    try{
      const socket = new WebSocket(wsUrl);
      socket.onopen = function(){
        if(pollHandle){ clearInterval(pollHandle); pollHandle = null; }
      };
      socket.onmessage = function(evt){
        try{
          const data = JSON.parse(evt.data);
          if(data.type === 'unread_count'){
            updateBadge(data.unread || 0);
            // if dropdown open, refresh its contents
            if(notifDropdown && notifDropdown.style.display === 'block') loadNotifications();
          }
        }catch(e){ console.error('WS parse', e); }
      };
      socket.onclose = function(){
        // restart polling as fallback
        if(!pollHandle) pollHandle = startPolling();
      };
      socket.onerror = function(){
        if(!pollHandle) pollHandle = startPolling();
      };
      return true;
    }catch(e){
      return false;
    }
  }

  if(!startWebSocket()){ pollHandle = startPolling(); }

});
