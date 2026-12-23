/* Student chat window: sends questions to /api/chat and shows the answers. */
(function () {
  "use strict";

  const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
  const messages = document.getElementById("messages");
  const form = document.getElementById("chatForm");
  const input = document.getElementById("messageInput");
  const sendBtn = document.getElementById("sendBtn");
  const typing = document.getElementById("typing");
  let busy = false;

  function nowTime() {
    return new Date().toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
  }

  // Escape first (so no HTML from the server/database can run), then apply
  // the tiny formatting we support: **bold** and line breaks.
  function formatText(text) {
    const escaped = text
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
    return escaped
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/\n/g, "<br>");
  }

  function scrollDown() {
    messages.scrollTop = messages.scrollHeight;
  }

  function addUserMessage(text) {
    const wrap = document.createElement("div");
    wrap.className = "msg user";
    wrap.innerHTML = '<div class="bubble"></div><div class="meta"></div>';
    wrap.querySelector(".bubble").textContent = text;
    wrap.querySelector(".meta").textContent = nowTime();
    messages.appendChild(wrap);
    scrollDown();
  }

  function addBotMessage(data) {
    const wrap = document.createElement("div");
    wrap.className = "msg bot" + (data.answered === false ? " unsure" : "");
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.innerHTML = formatText(data.reply);
    wrap.appendChild(bubble);

    if (data.suggestions && data.suggestions.length) {
      const sug = document.createElement("div");
      sug.className = "suggestions";
      const label = document.createElement("div");
      label.className = "sug-label";
      const ur = data.lang === "ur";
      label.textContent = data.answered === false
        ? (ur ? "Kya aap yeh poochna chahte hain:" : "Did you mean:")
        : (ur ? "Mutaliqa sawalat:" : "Related questions:");
      sug.appendChild(label);
      data.suggestions.forEach(function (q) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "btn btn-sm sug-btn";
        b.textContent = q;
        b.addEventListener("click", function () { send(q); });
        sug.appendChild(b);
      });
      wrap.appendChild(sug);
    }

    const meta = document.createElement("div");
    meta.className = "meta";
    const time = document.createElement("span");
    time.textContent = data.time || nowTime();
    meta.appendChild(time);

    if (data.log_id) {
      const fb = document.createElement("span");
      fb.className = "feedback";
      fb.innerHTML =
        '<button type="button" class="fb-btn" data-rating="1" title="Helpful" aria-label="Helpful">👍</button>' +
        '<button type="button" class="fb-btn" data-rating="-1" title="Not helpful" aria-label="Not helpful">👎</button>';
      fb.querySelectorAll(".fb-btn").forEach(function (btn) {
        btn.addEventListener("click", function () {
          sendFeedback(data.log_id, parseInt(btn.dataset.rating, 10), fb, btn);
        });
      });
      meta.appendChild(fb);
    }
    wrap.appendChild(meta);
    messages.appendChild(wrap);
    scrollDown();
  }

  function postJSON(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
      credentials: "same-origin",
      body: JSON.stringify(body),
    }).then(function (r) {
      return r.json().then(function (j) {
        if (!r.ok) { throw new Error(j.error || "Request failed"); }
        return j;
      });
    });
  }

  function sendFeedback(logId, rating, container, clicked) {
    postJSON("/api/feedback", { log_id: logId, rating: rating })
      .then(function () {
        container.querySelectorAll(".fb-btn").forEach(function (b) { b.classList.remove("chosen"); });
        clicked.classList.add("chosen");
        container.setAttribute("data-thanks", "Thanks!");
      })
      .catch(function () { container.setAttribute("data-thanks", "Could not save"); });
  }

  function setBusy(state) {
    busy = state;
    sendBtn.disabled = state;
    typing.classList.toggle("d-none", !state);
    if (state) { messages.appendChild(typing); scrollDown(); }
  }

  function send(text) {
    text = (text || "").trim();
    if (!text || busy) { return; }
    addUserMessage(text);
    input.value = "";
    setBusy(true);
    const started = Date.now();
    postJSON("/api/chat", { message: text })
      .then(function (data) {
        // Short natural "typing" pause (at least 500 ms).
        const wait = Math.max(0, 500 - (Date.now() - started));
        setTimeout(function () { setBusy(false); addBotMessage(data); }, wait);
      })
      .catch(function (err) {
        setBusy(false);
        addBotMessage({ reply: "Sorry, something went wrong (" + err.message + "). Please try again.", answered: false });
      })
      .finally(function () { input.focus(); });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    send(input.value);
  });

  document.querySelectorAll(".quick-btn").forEach(function (btn) {
    btn.addEventListener("click", function () { send(btn.dataset.question); });
  });

  document.getElementById("resetBtn").addEventListener("click", function () {
    postJSON("/api/reset", {}).finally(function () {
      messages.querySelectorAll(".msg:not(:first-child)").forEach(function (m) { m.remove(); });
      input.focus();
    });
  });

  input.focus();
})();
