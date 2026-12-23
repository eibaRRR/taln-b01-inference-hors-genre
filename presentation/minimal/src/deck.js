(function () {
  'use strict';
  var params = new URLSearchParams(location.search);
  if (params.has('capture')) document.documentElement.classList.add('capture');

  var viewport = document.getElementById('viewport');
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var panel = document.getElementById('notes-panel');
  var notesTitle = document.getElementById('notes-title');
  var notesBody = document.getElementById('notes-body');
  var current = 0;
  var hintTimer = null;

  function fit() {
    var s = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
    var ox = (window.innerWidth - 1920 * s) / 2;
    var oy = (window.innerHeight - 1080 * s) / 2;
    viewport.style.setProperty('--scale', String(s));
    viewport.style.setProperty('--ox', ox + 'px');
    viewport.style.setProperty('--oy', oy + 'px');
  }

  function renderNotes(slide) {
    var note = slide.getAttribute('data-notes') || '';
    notesTitle.textContent = 'Notes orateur · ' + note.split('\n')[0];
    notesBody.textContent = note.split('\n').slice(1).join('\n');
  }

  function show(i, opts) {
    current = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach(function (slide, k) {
      slide.classList.toggle('active', k === current);
    });
    renderNotes(slides[current]);
    if (history.replaceState) {
      var hash = '#' + (current + 1);
      if (location.hash !== hash) history.replaceState(null, '', hash);
    }
    if (!opts || !opts.silent) flashHint();
  }

  function toggleNotes() {
    panel.classList.toggle('open');
  }

  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen();
    } else if (document.exitFullscreen) {
      document.exitFullscreen();
    }
  }

  function flashHint() {
    document.body.classList.add('show-ui');
    window.clearTimeout(hintTimer);
    hintTimer = window.setTimeout(function () {
      document.body.classList.remove('show-ui');
    }, 2200);
  }

  document.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var key = e.key;
    if (key === 'ArrowRight' || key === 'PageDown' || key === ' ') {
      e.preventDefault(); show(current + 1);
    } else if (key === 'ArrowLeft' || key === 'PageUp') {
      e.preventDefault(); show(current - 1);
    } else if (key === 'Home') {
      e.preventDefault(); show(0);
    } else if (key === 'End') {
      e.preventDefault(); show(slides.length - 1);
    } else if (key === 'f' || key === 'F') {
      e.preventDefault(); toggleFullscreen();
    } else if (key === 'n' || key === 'N') {
      e.preventDefault(); toggleNotes();
    } else if (key === 'Escape') {
      panel.classList.remove('open');
    }
  });

  document.addEventListener('mousemove', flashHint);
  window.addEventListener('resize', fit);

  fit();
  var start = 0;
  var m = /^#(\d+)$/.exec(location.hash || '');
  if (m) start = parseInt(m[1], 10) - 1;
  show(start, { silent: true });

  window.deck = { show: show, next: function () { show(current + 1); }, prev: function () { show(current - 1); }, current: function () { return current; } };
})();
