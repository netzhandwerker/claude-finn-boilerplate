/**
 * claude-finn-boilerplate widget — vanilla JS, no dependencies.
 *
 * Usage:
 *   <script src="https://your-domain.tld/finn.js" defer></script>
 *   <script>
 *     window.FINN_CONFIG = {
 *       apiUrl: 'https://your-domain.tld/api/chat',
 *       welcomeMessage: 'Hi! How can I help?',
 *       consentText: 'I agree that my message will be sent to Anthropic Claude.'
 *     };
 *   </script>
 */
(function () {
  "use strict";

  const cfg = Object.assign({
    apiUrl: "/api/chat",
    welcomeMessage: "Hi! How can I help?",
    consentText: "I agree that my message will be sent to Anthropic Claude for processing. No prompts or responses are stored.",
    primaryColor: "#1a1a1a",
    accentColor: "#5b8def",
  }, window.FINN_CONFIG || {});

  const state = {
    open: false,
    consented: false,
    messages: [],
    streaming: false,
  };

  // --- Styles
  const css = `
    .finn-toggle { position: fixed; bottom: 24px; right: 24px; width: 56px; height: 56px; border-radius: 50%; background: ${cfg.primaryColor}; color: #fff; border: 0; cursor: pointer; box-shadow: 0 4px 12px rgba(0,0,0,.15); font-size: 24px; z-index: 99999; }
    .finn-panel { position: fixed; bottom: 96px; right: 24px; width: 360px; max-width: calc(100vw - 32px); height: 520px; max-height: calc(100vh - 128px); background: #fff; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,.18); display: none; flex-direction: column; z-index: 99999; font-family: system-ui, sans-serif; }
    .finn-panel.open { display: flex; }
    .finn-header { padding: 16px; border-bottom: 1px solid #eee; font-weight: 600; }
    .finn-messages { flex: 1; overflow-y: auto; padding: 16px; }
    .finn-msg { margin-bottom: 12px; line-height: 1.5; font-size: 14px; }
    .finn-msg.user { text-align: right; }
    .finn-msg .bubble { display: inline-block; padding: 8px 12px; border-radius: 12px; max-width: 85%; }
    .finn-msg.user .bubble { background: ${cfg.accentColor}; color: #fff; }
    .finn-msg.assistant .bubble { background: #f3f4f6; color: #111; }
    .finn-consent { padding: 16px; font-size: 13px; line-height: 1.5; }
    .finn-consent label { display: block; margin-bottom: 12px; }
    .finn-input-wrap { border-top: 1px solid #eee; padding: 12px; display: flex; gap: 8px; }
    .finn-input { flex: 1; padding: 8px 12px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; font-family: inherit; }
    .finn-send { padding: 8px 16px; background: ${cfg.primaryColor}; color: #fff; border: 0; border-radius: 8px; cursor: pointer; }
    .finn-send:disabled { opacity: .5; cursor: not-allowed; }
  `;
  const style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  // --- DOM
  const root = document.createElement("div");
  root.innerHTML = `
    <button class="finn-toggle" aria-label="Open chat">💬</button>
    <div class="finn-panel" role="dialog" aria-label="Chat">
      <div class="finn-header">Chat</div>
      <div class="finn-messages"></div>
      <div class="finn-consent">
        <label><input type="checkbox" class="finn-consent-cb"> ${cfg.consentText}</label>
      </div>
      <div class="finn-input-wrap">
        <input class="finn-input" type="text" placeholder="Your message..." disabled>
        <button class="finn-send" disabled>Send</button>
      </div>
    </div>
  `;
  document.body.appendChild(root);

  const toggle = root.querySelector(".finn-toggle");
  const panel = root.querySelector(".finn-panel");
  const messagesEl = root.querySelector(".finn-messages");
  const consentEl = root.querySelector(".finn-consent");
  const consentCb = root.querySelector(".finn-consent-cb");
  const input = root.querySelector(".finn-input");
  const sendBtn = root.querySelector(".finn-send");

  function render() {
    messagesEl.innerHTML = "";
    if (!state.messages.length) {
      addMessage("assistant", cfg.welcomeMessage);
    }
    state.messages.forEach(m => addMessage(m.role, m.content));
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function addMessage(role, content) {
    const div = document.createElement("div");
    div.className = "finn-msg " + role;
    div.innerHTML = `<span class="bubble"></span>`;
    div.querySelector(".bubble").textContent = content;
    messagesEl.appendChild(div);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return div.querySelector(".bubble");
  }

  toggle.addEventListener("click", () => {
    state.open = !state.open;
    panel.classList.toggle("open", state.open);
    if (state.open && !state.messages.length) render();
  });

  consentCb.addEventListener("change", () => {
    state.consented = consentCb.checked;
    input.disabled = !state.consented;
    sendBtn.disabled = !state.consented;
    if (state.consented) consentEl.style.display = "none";
  });

  async function send() {
    const text = input.value.trim();
    if (!text || state.streaming) return;
    state.messages.push({ role: "user", content: text });
    addMessage("user", text);
    input.value = "";
    state.streaming = true;
    sendBtn.disabled = true;

    const bubble = addMessage("assistant", "");

    try {
      const res = await fetch(cfg.apiUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: state.messages, consent: true }),
      });
      if (!res.ok) throw new Error("HTTP " + res.status);

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buf = "", reply = "";
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += decoder.decode(value, { stream: true });
        const lines = buf.split("\n\n");
        buf = lines.pop() || "";
        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const payload = JSON.parse(line.slice(6));
          if (payload.type === "delta") {
            reply += payload.text;
            bubble.textContent = reply;
            messagesEl.scrollTop = messagesEl.scrollHeight;
          } else if (payload.type === "error") {
            bubble.textContent = "Error: " + payload.message;
          }
        }
      }
      state.messages.push({ role: "assistant", content: reply });
    } catch (e) {
      bubble.textContent = "Connection error: " + e.message;
    } finally {
      state.streaming = false;
      sendBtn.disabled = false;
    }
  }

  sendBtn.addEventListener("click", send);
  input.addEventListener("keydown", e => { if (e.key === "Enter") send(); });
})();
