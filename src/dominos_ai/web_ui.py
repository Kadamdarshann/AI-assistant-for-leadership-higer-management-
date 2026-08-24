"""Small dependency-free browser UI for the assistant."""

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
      color-scheme: light;
      font-family: Arial, sans-serif;
      background: #f5f7fb;
      color: #172033;
    }
    body {
      margin: 0;
      min-height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr auto;
    }
    header {
      background: #0b5cab;
      color: white;
      padding: 18px 24px;
    }
    h1 {
      margin: 0;
      font-size: 22px;
      letter-spacing: 0;
    }
    main {
      width: min(960px, calc(100% - 32px));
      margin: 24px auto;
      display: grid;
      gap: 16px;
    }
    #messages {
      background: white;
      border: 1px solid #d8dfec;
      min-height: 420px;
      padding: 16px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .message {
      max-width: 76%;
      padding: 12px 14px;
      border-radius: 8px;
      line-height: 1.45;
      white-space: pre-wrap;
    }
    .user {
      align-self: flex-end;
      background: #0b5cab;
      color: white;
    }
    .assistant {
      align-self: flex-start;
      background: #eef2f8;
      color: #172033;
    }
    form {
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 10px;
    }
    input {
      font: inherit;
      padding: 12px 14px;
      border: 1px solid #c7d0df;
      border-radius: 6px;
    }
    button {
      font: inherit;
      border: 0;
      border-radius: 6px;
      padding: 0 18px;
      background: #0b5cab;
      color: white;
      cursor: pointer;
    }
    button:disabled {
      opacity: 0.65;
      cursor: wait;
    }
    .examples {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .example {
      border: 1px solid #c7d0df;
      background: white;
      color: #172033;
      padding: 8px 10px;
    }
  </style>
</head>
<body>
  <header>
    <h1>Domino's Internal AI Assistant</h1>
  </header>
  <main>
    <section id="messages" aria-live="polite"></section>
    <div class="examples">
      <button class="example" type="button">Give me customer details for mobile number 9876543210.</button>
      <button class="example" type="button">Which product had the maximum sales during the last quarter?</button>
      <button class="example" type="button">Which product has the lowest sales, and who was the last customer who bought it?</button>
    </div>
    <form id="chat-form">
      <input id="message-input" autocomplete="off" placeholder="Ask a management question" required>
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
        input.value = button.textContent;
        input.focus();
      });
    });

    addMessage("assistant", "Ask me about customer lookup, last quarter sales, or the lowest-revenue purchased product.");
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

