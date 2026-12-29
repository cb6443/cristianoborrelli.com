// Live Clio on the "Ask the Archeologist" page.
// Flow: status check -> consent + bot check -> gatekeeper pass -> LiveKit room with Clio.
// No keys here: the gatekeeper holds them. The Turnstile site key is public.
(function () {
  var box = document.getElementById('clioBox');
  if (!box) return;
  var GK = box.dataset.gk, LANG = box.dataset.lang, M = JSON.parse(box.dataset.msgs);
  var start = document.getElementById('clioStart'), end = document.getElementById('clioEnd');
  var consent = document.getElementById('clioConsent'), msg = document.getElementById('clioMsg');
  var stage = document.getElementById('clioStage'), tsEl = document.getElementById('clioTs');
  var token = null, room = null, timer = null, widget = null, closed = false;
  var LK_SRC = 'https://cdn.jsdelivr.net/npm/livekit-client@2/dist/livekit-client.umd.min.js';
  var MAX = 90;

  function say(key) { msg.textContent = M[key] || key; }
  function ready() { start.disabled = closed || !consent.checked || !token; }
  function close(key) { closed = true; say(key); start.disabled = true; consent.disabled = true; }

  // 1. Is Clio available this month / right now?
  fetch(GK + '/status').then(function (r) { return r.json(); }).then(function (s) {
    if (!s.open) close(s.reason === 'busy' ? 'busy' : 'monthly');
  }).catch(function () { close('error'); });

  // 2. Bot check (Cloudflare Turnstile), rendered once the script has loaded
  function renderTs() {
    if (!window.turnstile) return setTimeout(renderTs, 200);
    widget = turnstile.render(tsEl, {
      sitekey: tsEl.dataset.sitekey, language: LANG,
      callback: function (t) { token = t; ready(); },
      'expired-callback': function () { token = null; ready(); },
      'error-callback': function () { say('bot'); }
    });
  }
  renderTs();
  consent.addEventListener('change', ready);

  function loadLiveKit() {
    return new Promise(function (ok, fail) {
      if (window.LivekitClient) return ok();
      var s = document.createElement('script');
      s.src = LK_SRC; s.onload = ok; s.onerror = fail;
      document.head.appendChild(s);
    });
  }

  function finish(key) {
    clearInterval(timer);
    end.hidden = true; start.hidden = false;
    if (key) say(key);
    // one call per day anyway: keep the button off after a conversation
    closed = true; start.disabled = true;
  }

  // 3. Start the conversation
  start.addEventListener('click', function () {
    start.disabled = true; say('coming');
    fetch(GK + '/session', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ turnstile: token, lang: LANG })
    }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (res) {
        if (!res.ok) {
          var e = res.j.error;
          var key = e === 'daily-limit' ? 'daily' : e === 'busy' ? 'busy' : e === 'monthly' ? 'monthly' : e === 'bot-check' ? 'bot' : 'error';
          if (key === 'bot' && widget !== null) { turnstile.reset(widget); token = null; }
          return finish(key);
        }
        return loadLiveKit().then(function () { return join(res.j); });
      })
      .catch(function () { finish('error'); });
  });

  function join(pass) {
    var L = window.LivekitClient;
    room = new L.Room({ adaptiveStream: true });
    room.on(L.RoomEvent.TrackSubscribed, function (track) {
      var el = track.attach();
      if (track.kind === L.Track.Kind.Video) {
        el.className = 'cliovideo'; stage.innerHTML = ''; stage.appendChild(el);
        say('live'); countdown();
      } else { el.hidden = true; document.body.appendChild(el); }
    });
    room.on(L.RoomEvent.Disconnected, function () { finish('ended'); });
    return room.connect(pass.url, pass.token)
      .then(function () { return room.startAudio(); })
      .then(function () { return room.localParticipant.setMicrophoneEnabled(true); })
      .then(function () { start.hidden = true; end.hidden = false; })
      .catch(function (err) {
        if (room) room.disconnect();
        finish(err && err.name === 'NotAllowedError' ? 'mic' : 'error');
      });
  }

  function countdown() {
    var left = MAX;
    clearInterval(timer);
    timer = setInterval(function () {
      left -= 1;
      if (left >= 0) msg.textContent = M.live + ' · ' + left + ' ' + M.left;
    }, 1000);
  }

  end.addEventListener('click', function () { if (room) room.disconnect(); });
})();
