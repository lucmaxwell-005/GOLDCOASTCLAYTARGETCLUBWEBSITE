/* Preserve the existing search UI using the recovered public page content. */
(() => {
  'use strict';
  const query = new URLSearchParams(location.search);
  if (query.has('s') && location.pathname !== '/search/') {
    location.replace('/search/?s=' + encodeURIComponent(query.get('s')));
    return;
  }
  document.addEventListener('submit', event => {
    const form = event.target;
    if (!(form instanceof HTMLFormElement)) return;
    if (new URL(form.action, location.href).pathname.endsWith('/wp-comments-post.php')) {
      event.preventDefault();event.stopImmediatePropagation();
      let notice=form.querySelector('[data-recovery-comment-status]');
      if (!notice) {
        notice=document.createElement('p');notice.dataset.recoveryCommentStatus='';
        notice.setAttribute('role','status');form.prepend(notice);
      }
      notice.textContent='New comments require the original WordPress service and are unavailable in this recovered copy. Existing published comments remain readable.';
      return;
    }
    const field = form.querySelector('input[name="s"]');
    if (!field) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    location.assign('/search/?s=' + encodeURIComponent(field.value));
  }, true);
  // Enfold's incremental search calls PHP; full searches above work locally.
  document.addEventListener('keyup', event => {
    if (event.target.matches('input[name="s"]')) event.stopImmediatePropagation();
  }, true);
  // Share buttons embed the old domain (plain or URI-encoded) as the shared
  // page or image. Point them at the domain serving this copy, which may differ
  // once the old domain changes ownership; WordPress ?p= shortlinks mean this page.
  const oldOrigin = /https?(?::\/\/|%3A%2F%2F)(?:www\.)?goldcoastclaytargetclub\.com((?:\/|%2F)[^&"\s]*)?/gi;
  for (const link of document.querySelectorAll('a[href*="goldcoastclaytargetclub.com"]')) {
    if (!link.closest('.av-share-box, .av-social-sharing-box')) continue;
    link.href = link.href.replace(oldOrigin, (match, path = '/') => {
      // Keep the path's own encoding in the plain form; decode only the encoded form.
      const encoded = !match.includes('://');
      const plainPath = encoded ? decodeURIComponent(path) : path;
      const target = /^\/\?p=\d+$/.test(plainPath) ? location.origin + location.pathname : location.origin + plainPath;
      return encoded ? encodeURIComponent(target) : target;
    });
  }
  // Preparation localises mail share bodies; recipients need an absolute URL.
  for (const link of document.querySelectorAll('.av-share-box a[href^="mailto:"], .av-social-sharing-box a[href^="mailto:"]')) {
    link.href = link.getAttribute('href').replace(/([?&]body=)([^&]*)/i, (match, prefix, encodedBody) => {
      let body;
      try { body = decodeURIComponent(encodedBody); } catch { return match; }
      if (!body.startsWith('/') || body.startsWith('//')) return match;
      return prefix + encodeURIComponent(new URL(body, location.origin).href);
    });
  }
  if (query.has('page_id') || query.has('p')) {
    const main = document.querySelector('main, #main');
    if (main) {
      const note = document.createElement('p');
      note.setAttribute('role', 'status');
      note.textContent = 'This legacy page link was unavailable on the original website. Please use the navigation menu.';
      const wrap = document.createElement('div');
      wrap.className = 'container';
      wrap.append(note);
      main.prepend(wrap);
    }
  }
  const results = document.getElementById('search-results');
  if (!results) return;
  const value = (query.get('s') || '').trim().slice(0,200);
  const status = document.getElementById('search-status');
  if (!value) return;
  status.textContent = 'Searching…';
  fetch('/assets/search-index.json').then(r => {
    if (!r.ok) throw new Error('Search index unavailable');
    return r.json();
  }).then(pages => {
    const words = value.toLocaleLowerCase('en-AU').split(/\s+/).filter(Boolean);
    const matches = pages.filter(p => words.every(w => (p.title+' '+p.text).toLocaleLowerCase('en-AU').includes(w)));
    status.textContent = matches.length + ' results for “' + value + '”';
    for (const page of matches) {
      const article=document.createElement('article');
      const heading=document.createElement('h2');
      const link=document.createElement('a');
      link.href=page.url;link.textContent=page.title;heading.append(link);
      const excerpt=document.createElement('p');
      const index=Math.max(0,page.text.toLocaleLowerCase('en-AU').indexOf(words[0])-80);
      excerpt.textContent=(index?'…':'')+page.text.slice(index,index+260)+'…';
      article.append(heading,excerpt);results.append(article);
    }
  }).catch(() => { status.textContent='Search is temporarily unavailable. Please use the navigation menu.'; });
})();
