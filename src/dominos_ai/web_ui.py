"""Dependency-free high-performance browser UI with modern Dark Theme for Domino's Assistant."""

from __future__ import annotations

import json
import logging
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from dominos_ai.cli import build_controller


HOST = "127.0.0.1"
PORT = 8000


HTML_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Domino's Internal AI Assistant</title>
  <style>
    :root {
      color-scheme: dark;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      background: #0B132B;
      color: #F8FAFC;
    }
    * {
      box-sizing: border-box;
    }
    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr;
      background: #0B132B;
    }
    header {
      background: linear-gradient(135deg, #0B3C5D 0%, #001F3F 100%);
      border-bottom: 1px solid #1E3A8A;
      color: white;
      padding: 16px 24px;
      box-shadow: 0 4px 16px rgba(0,0,0,0.4);
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    h1 {
      margin: 0;
      font-size: 20px;
      font-weight: 700;
      letter-spacing: -0.5px;
    }
    .badge {
      background-color: #E31837;
      color: white;
      padding: 4px 10px;
      border-radius: 14px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    .status-tag {
      font-size: 12px;
      color: #38BDF8;
      background: #1E293B;
      border: 1px solid #334155;
      padding: 6px 12px;
      border-radius: 8px;
      font-weight: 600;
    }
    main {
      width: min(1000px, calc(100% - 32px));
      margin: 20px auto;
      display: grid;
      grid-template-rows: 1fr auto auto;
      gap: 14px;
      height: calc(100vh - 100px);
    }
    #messages {
      background: #0F172A;
      border: 1px solid #1E293B;
      border-radius: 12px;
      padding: 20px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 14px;
      box-shadow: inset 0 2px 4px rgba(0,0,0,0.3);
    }
    .message {
      max-width: 80%;
      padding: 14px 18px;
      border-radius: 10px;
      line-height: 1.55;
      white-space: pre-wrap;
      font-size: 14.5px;
      word-break: break-word;
    }
    .user {
      align-self: flex-end;
      background: #0078AE;
      color: white;
      border-bottom-right-radius: 2px;
      box-shadow: 0 4px 12px rgba(0, 120, 174, 0.25);
    }
    .assistant {
      align-self: flex-start;
      background: #1E293B;
      color: #F8FAFC;
      border: 1px solid #334155;
      border-bottom-left-radius: 2px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }
    .examples {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .example {
      border: 1px solid #334155;
      background: #1E293B;
      color: #E2E8F0;
      padding: 8px 12px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 12.5px;
      font-weight: 500;
      transition: all 0.2s ease;
    }
    .example:hover {
      background: #0078AE;
      color: white;
      border-color: #38BDF8;
      transform: translateY(-1px);
    }
    form {
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 10px;
    }
    input {
      font: inherit;
      padding: 14px 18px;
      background: #0F172A;
      color: #F8FAFC;
      border: 1px solid #334155;
      border-radius: 8px;
      font-size: 14px;
      outline: none;
    }
    input:focus {
      border-color: #38BDF8;
      box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.2);
    }
    button[type="submit"] {
      font: inherit;
      border: 0;
      border-radius: 8px;
      padding: 0 24px;
      background: #0078AE;
      color: white;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s ease;
    }
    button[type="submit"]:hover {
      background: #0093D8;
    }
    button:disabled {
      opacity: 0.5;
      cursor: wait;
    }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>🍕 Domino's Internal AI Assistant</h1>
      <span class="badge">Executive Ops</span>
    </div>
    <div class="status-tag">🟢 SQLite Online</div>
  </header>
  <main>
    <section id="messages" aria-live="polite"></section>
    <div class="examples">
      <button class="example" type="button">🌟 What are our star products?</button>
      <button class="example" type="button">👤 Look up customer details for customer ID 5.</button>
      <button class="example" type="button">🍕 What did he order?</button>
      <button class="example" type="button">💬 What is the customer feedback on Farmhouse Pizza?</button>
      <button class="example" type="button">💬 Show feedback for Butterscotch Mousse Cake</button>
      <button class="example" type="button">📊 Which product had maximum sales in last quarter?</button>
      <button class="example" type="button">📉 Which product has lowest sales, and who was the last customer?</button>
    </div>
    <form id="chat-form">
      <input id="message-input" autocomplete="off" placeholder="Ask an operational question (e.g. 'What are our star products?')" required>
      <button id="send-button" type="submit">Send</button>
    </form>
  </main>
  <script>
    const messages = document.querySelector("#messages");
    const form = document.querySelector("#chat-form");
    const input = document.querySelector("#message-input");
    const sendButton = document.querySelector("#send-button");

    function addMessage(role, text) {
      const item = document.createElement("div");
      item.className = `message ${role}`;
      item.textContent = text;
      messages.appendChild(item);
      messages.scrollTop = messages.scrollHeight;
    }

    async function sendMessage(text) {
      addMessage("user", text);
      sendButton.disabled = true;
      try {
        const response = await fetch("/chat", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({message: text})
        });
        const payload = await response.json();
        addMessage("assistant", payload.response || "No response returned.");
      } catch (error) {
        addMessage("assistant", "Sorry, the UI could not reach the local assistant server.");
      } finally {
        sendButton.disabled = false;
        input.focus();
      }
    }

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = "";
      sendMessage(text);
    });

    document.querySelectorAll(".example").forEach((button) => {
      button.addEventListener("click", () => {
        let text = button.textContent;
        // Strip leading icon if needed
        text = text.replace(/^[🌟👤🍕💬📊📉]\\s*/, '');
        sendMessage(text);
      });
    });

    addMessage("assistant", "👋 Welcome to Domino\'s Internal AI Assistant. Ask me about customer profiles, order item breakdowns, star products, sales analytics, or customer feedback!");
  </script>
</body>
</html>
"""


class ChatRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler for the local browser UI."""

    controller = build_controller()

    def do_GET(self) -> None:
        """Serve the chat page."""

        parsed_path = urlparse(self.path)
        if parsed_path.path != "/":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        body = HTML_PAGE.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        """Handle one chat message."""

        parsed_path = urlparse(self.path)
        if parsed_path.path != "/chat":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length)

        try:
            payload = json.loads(body.decode("utf-8"))
            message = str(payload.get("message", "")).strip()
            if not message:
                raise ValueError("message is required")
            response = self.controller.handle_message(message)
            self._send_json({"response": response})
        except Exception as exc:
            logging.exception("Failed to handle UI chat request")
            self._send_json({"response": f"Sorry, I could not process that request safely. Error: {exc}"})

    def log_message(self, format: str, *args: object) -> None:
        """Route built-in HTTP logs through the logging module."""

        logging.info(format, *args)

    def _send_json(self, payload: dict[str, str]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    """Run the local web UI."""

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    server = ThreadingHTTPServer((HOST, PORT), ChatRequestHandler)
    print(f"Open this in your browser: http://{HOST}:{PORT}")
    print("Press Ctrl+C in this terminal to stop the UI.")
    server.serve_forever()


if __name__ == "__main__":
    main()
