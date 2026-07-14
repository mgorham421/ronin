const chatBox = document.getElementById("chat-box");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const clearButton = document.getElementById("clear-button");

function addMessage(text, sender) {
  const messageDiv = document.createElement("div");

  messageDiv.classList.add("message", sender);
  messageDiv.textContent = text;

  chatBox.appendChild(messageDiv);
  chatBox.scrollTop = chatBox.scrollHeight;

  return messageDiv;
}

function setControlsDisabled(disabled) {
  sendButton.disabled = disabled;
  clearButton.disabled = disabled;
  messageInput.disabled = disabled;
}

async function sendMessage() {
  const message = messageInput.value.trim();

  if (!message) {
    return;
  }

  addMessage(message, "user");
  messageInput.value = "";

  setControlsDisabled(true);

  const loadingMessage = addMessage(
    "R0N1N is thinking...",
    "bot"
  );

  try {
    const response = await fetch(
      "http://127.0.0.1:8000/chat",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          message: message
        })
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "The backend returned an error."
      );
    }

    loadingMessage.textContent =
      data.reply || "No response received.";

  } catch (error) {
    loadingMessage.textContent =
      `Error: ${error.message}`;

    console.error(error);

  } finally {
    setControlsDisabled(false);
    messageInput.focus();
  }
}

async function clearChat() {
  setControlsDisabled(true);

  try {
    const response = await fetch(
      "http://127.0.0.1:8000/clear",
      {
        method: "POST"
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Could not clear the conversation."
      );
    }

    chatBox.innerHTML = "";

    addMessage(
      "Conversation cleared. What would you like to talk about?",
      "bot"
    );

  } catch (error) {
    addMessage(
      `Error clearing conversation: ${error.message}`,
      "bot"
    );

    console.error(error);

  } finally {
    setControlsDisabled(false);
    messageInput.focus();
  }
}

sendButton.addEventListener("click", sendMessage);
clearButton.addEventListener("click", clearChat);

messageInput.addEventListener("keydown", function (event) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
});

addMessage(
  "R0N1N online. How can I help you today?",
  "bot"
);

messageInput.focus();