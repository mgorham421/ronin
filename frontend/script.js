const API_URL = "http://127.0.0.1:8000";

const chatBox = document.getElementById("chat-box");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const clearButton = document.getElementById("clear-button");
const uploadButton = document.getElementById("upload-button");
const fileInput = document.getElementById("file-input");

const documentsList =
  document.getElementById("documents-list");

const refreshDocumentsButton =
  document.getElementById("refresh-documents-button");

// These are optional until we confirm the exact IDs in index.html.
const newChatButton =
  document.getElementById("new-chat-button") ||
  document.getElementById("new-chat");

const conversationsList =
  document.getElementById("conversations-list") ||
  document.getElementById("chat-list");

let activeConversationId = null;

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

  if (newChatButton) {
    newChatButton.disabled = disabled;
  }
}

function showWelcomeMessage() {
  chatBox.innerHTML = "";

  addMessage(
    "R0N1N online. How can I help you today?",
    "bot"
  );
}

async function loadConversations() {
  if (!conversationsList) {
    return;
  }

  try {
    const response = await fetch(
      `${API_URL}/conversations`
    );

    const conversations = await response.json();

    if (!response.ok) {
      throw new Error(
        conversations.detail ||
        "Could not load conversations."
      );
    }

    conversationsList.innerHTML = "";

    if (conversations.length === 0) {
      const emptyMessage = document.createElement("div");
      emptyMessage.textContent = "No saved chats";
      emptyMessage.classList.add("empty-conversations");

      conversationsList.appendChild(emptyMessage);
      return;
    }

    conversations.forEach((conversation) => {
      const conversationButton =
        document.createElement("button");

      conversationButton.type = "button";
      conversationButton.classList.add(
        "conversation-item"
      );

      conversationButton.textContent =
        conversation.title || "New Chat";

      conversationButton.dataset.conversationId =
        conversation.id;

      if (conversation.id === activeConversationId) {
        conversationButton.classList.add("active");
      }

      conversationButton.addEventListener(
        "click",
        () => loadConversation(conversation.id)
      );

      conversationsList.appendChild(
        conversationButton
      );
    });

  } catch (error) {
    console.error(
      "Error loading conversations:",
      error
    );
  }
}

async function loadConversation(conversationId) {
  setControlsDisabled(true);

  try {
    const response = await fetch(
      `${API_URL}/conversations/${conversationId}`
    );

    const conversation = await response.json();

    if (!response.ok) {
      throw new Error(
        conversation.detail ||
        "Could not load the conversation."
      );
    }

    activeConversationId = conversation.id;
    chatBox.innerHTML = "";

    if (conversation.messages.length === 0) {
      addMessage(
        "This conversation is empty. Send a message to begin.",
        "bot"
      );
    } else {
      conversation.messages.forEach((message) => {
        const sender =
          message.role === "user" ? "user" : "bot";

        addMessage(message.content, sender);
      });
    }

    await loadConversations();

  } catch (error) {
    addMessage(
      `Error loading conversation: ${error.message}`,
      "bot"
    );

    console.error(error);

  } finally {
    setControlsDisabled(false);
    messageInput.focus();
  }
}

async function createNewChat() {
  setControlsDisabled(true);

  try {
    const response = await fetch(
      `${API_URL}/new_chat`,
      {
        method: "POST"
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail ||
        "Could not create a new chat."
      );
    }

    activeConversationId = data.id;

    chatBox.innerHTML = "";

    addMessage(
      "Started a new chat. What would you like to talk about?",
      "bot"
    );

    await loadConversations();

  } catch (error) {
    addMessage(
      `Error creating new chat: ${error.message}`,
      "bot"
    );

    console.error(error);

  } finally {
    setControlsDisabled(false);
    messageInput.focus();
  }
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
    const requestBody = {
      message: message,
      conversation_id: activeConversationId
    };

    const response = await fetch(
      `${API_URL}/chat`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(requestBody)
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail ||
        "The backend returned an error."
      );
    }

    loadingMessage.textContent =
      data.reply || "No response received.";

    activeConversationId = data.conversation_id;

    await loadConversations();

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
  if (activeConversationId === null) {
    showWelcomeMessage();
    messageInput.focus();
    return;
  }

  setControlsDisabled(true);

  try {
    const response = await fetch(
      `${API_URL}/clear?conversation_id=${activeConversationId}`,
      {
        method: "POST"
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail ||
        "Could not delete the conversation."
      );
    }

    activeConversationId = null;

    chatBox.innerHTML = "";

    addMessage(
      "Conversation deleted. Start a new chat whenever you're ready.",
      "bot"
    );

    await loadConversations();

  } catch (error) {
    addMessage(
      `Error deleting conversation: ${error.message}`,
      "bot"
    );

    console.error(error);

  } finally {
    setControlsDisabled(false);
    messageInput.focus();
  }
}

async function loadDocuments() {
  documentsList.textContent = "Loading documents...";

  try {
    const response = await fetch(
      `${API_URL}/documents`
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail ||
        "Could not load documents."
      );
    }

    documentsList.innerHTML = "";

    if (data.documents.length === 0) {
      documentsList.textContent =
        "No documents indexed.";
      return;
    }

    data.documents.forEach((indexedDocument) => {
      const documentItem =
        document.createElement("div");

      documentItem.classList.add("document-item");

      const documentInfo =
        document.createElement("span");

      documentInfo.textContent =
        `${indexedDocument.filename} ` +
        `(${indexedDocument.chunk_count} chunks)`;

      const deleteButton =
        document.createElement("button");

      deleteButton.type = "button";
      deleteButton.classList.add(
        "delete-document-button"
      );
      deleteButton.textContent = "Delete";

      deleteButton.addEventListener(
        "click",
        () => deleteDocument(indexedDocument.filename)
      );

      documentItem.appendChild(documentInfo);
      documentItem.appendChild(deleteButton);
      documentsList.appendChild(documentItem);
    });

  } catch (error) {
    documentsList.textContent =
      `Error: ${error.message}`;

    console.error(error);
  }
}


async function deleteDocument(filename) {
  const confirmed = window.confirm(
    `Delete ${filename} from R0N1N's memory?`
  );

  if (!confirmed) {
    return;
  }

  try {
    const response = await fetch(
      `${API_URL}/documents/${encodeURIComponent(filename)}`,
      {
        method: "DELETE"
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail ||
        "Could not delete the document."
      );
    }

    addMessage(
      `${data.filename} deleted successfully. ` +
      `${data.chunks_deleted} chunk(s) removed.`,
      "bot"
    );

    await loadDocuments();

  } catch (error) {
    addMessage(
      `Delete error: ${error.message}`,
      "bot"
    );

    console.error(error);
  }
}

async function uploadDocument(file) {
  if (!file) {
    return;
  }

  uploadButton.disabled = true;

  const uploadingMessage = addMessage(
    `Uploading ${file.name}...`,
    "bot"
  );

  try {
    const formData = new FormData();

    formData.append("file", file);

    const response = await fetch(
      `${API_URL}/documents/upload`,
      {
        method: "POST",
        body: formData
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail ||
        "Could not upload the document."
      );
    }

    uploadingMessage.textContent =
      `${data.filename} uploaded successfully. ` +
      `${data.chunks_saved} document chunk(s) indexed.`;

      await loadDocuments();

  } catch (error) {
    uploadingMessage.textContent =
      `Upload error: ${error.message}`;

    console.error(error);

  } finally {
    uploadButton.disabled = false;
    fileInput.value = "";
    messageInput.focus();
  }
}

refreshDocumentsButton.addEventListener(
  "click",
  loadDocuments
);

uploadButton.addEventListener(
  "click",
  () => fileInput.click()
);

fileInput.addEventListener(
  "change",
  () => {
    const file = fileInput.files[0];
    uploadDocument(file);
  }
);

sendButton.addEventListener("click", sendMessage);
clearButton.addEventListener("click", clearChat);

if (newChatButton) {
  newChatButton.addEventListener(
    "click",
    createNewChat
  );
}

messageInput.addEventListener(
  "keydown",
  function (event) {
    if (
      event.key === "Enter" &&
      !event.shiftKey
    ) {
      event.preventDefault();
      sendMessage();
    }
  }
);

showWelcomeMessage();
loadConversations();
loadDocuments();
messageInput.focus();