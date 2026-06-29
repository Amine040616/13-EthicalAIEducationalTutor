let sessionId = crypto.randomUUID();
let accessToken = localStorage.getItem("accessToken");
let refreshToken = localStorage.getItem("refreshToken");
let currentProfile = null;

function setText(id, text) {
    document.getElementById(id).textContent = text;
}

function setAuthenticated(profile) {
    currentProfile = profile;
    document.getElementById("authPanel").classList.add("d-none");
    document.getElementById("chatPanel").classList.remove("d-none");
    document.getElementById("profileBox").classList.remove("d-none");
    setAdminVisible(profile.role === "admin");
    refreshSafetyDashboard();
    refreshDocuments();
    refreshAnalytics();
    refreshRagGovernance();
    refreshEnterpriseAnalytics();
    refreshAdminConsole();
    refreshConversations();
    updateSessionLabel();
    setText("profileLabel", `${profile.full_name || profile.email} · ${profile.role}`);
}

function setUnauthenticated(message = "") {
    currentProfile = null;
    document.getElementById("authPanel").classList.remove("d-none");
    document.getElementById("chatPanel").classList.add("d-none");
    document.getElementById("profileBox").classList.add("d-none");
    setAdminVisible(false);
    setText("authStatus", message);
}

function setAdminVisible(isAdmin) {
    document.getElementById("adminConsolePanel").classList.toggle("d-none", !isAdmin);
    document.getElementById("adminNavButton").classList.toggle("d-none", !isAdmin);
}

function updateSessionLabel() {
    setText("sessionLabel", `Session ${sessionId.slice(0, 8)}`);
}

function updateSafetyModeHint() {
    const safetyLevel = document.getElementById("safetyLevelInput").value;
    const hint = safetyLevel === "STRICT"
        ? "STRICT also blocks political topics. Try a president/vote question to see the strict-only block."
        : "BALANCED allows safe educational political discussion while still blocking violence and abuse.";
    setText("safetyModeHint", hint);
}

async function apiFetch(url, options = {}) {
    const headers = options.headers || {};
    if (accessToken) {
        headers.Authorization = `Bearer ${accessToken}`;
    }

    const response = await fetch(url, {
        ...options,
        headers,
    });

    if (response.status === 401 && refreshToken) {
        const refreshed = await refreshTokens();
        if (refreshed) {
            return apiFetch(url, options);
        }
    }

    return response;
}

async function refreshTokens() {
    const response = await fetch("/auth/refresh", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({refresh_token: refreshToken}),
    });

    if (!response.ok) {
        logout();
        return false;
    }

    const data = await response.json();
    storeTokens(data);
    return true;
}

function storeTokens(data) {
    accessToken = data.access_token;
    refreshToken = data.refresh_token;
    localStorage.setItem("accessToken", accessToken);
    localStorage.setItem("refreshToken", refreshToken);
}

async function loadProfile() {
    if (!accessToken) {
        setUnauthenticated();
        return;
    }

    const response = await apiFetch("/users/me");
    if (!response.ok) {
        setUnauthenticated("Please login to continue.");
        return;
    }

    setAuthenticated(await response.json());
}

async function register() {
    const response = await fetch("/auth/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            email: document.getElementById("emailInput").value,
            password: document.getElementById("passwordInput").value,
            full_name: document.getElementById("nameInput").value,
            role: document.getElementById("roleInput").value,
        }),
    });

    await handleAuthResponse(response);
}

async function login() {
    const response = await fetch("/auth/login", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            email: document.getElementById("emailInput").value,
            password: document.getElementById("passwordInput").value,
        }),
    });

    await handleAuthResponse(response);
}

async function handleAuthResponse(response) {
    if (!response.ok) {
        const data = await response.json();
        setText("authStatus", data.detail || "Authentication failed.");
        return;
    }

    storeTokens(await response.json());
    await loadProfile();
}

async function logout() {
    if (accessToken) {
        await apiFetch("/auth/logout", {method: "POST"});
    }
    localStorage.removeItem("accessToken");
    localStorage.removeItem("refreshToken");
    accessToken = null;
    refreshToken = null;
    setUnauthenticated("Logged out.");
}

function appendMessage(chatBox, role, text) {
    const div = document.createElement("div");
    div.className = role === "user" ? "user-msg" : "bot-msg";

    const label = document.createElement("b");
    label.textContent = role === "user" ? "You:" : "AI:";

    const content = document.createElement("span");
    content.textContent = ` ${text}`;

    div.appendChild(label);
    div.appendChild(content);
    chatBox.appendChild(div);
}

function appendLoading(chatBox) {
    const div = document.createElement("div");
    div.className = "bot-msg loading-msg";

    const italic = document.createElement("i");
    italic.textContent = "Thinking...";

    div.appendChild(italic);
    chatBox.appendChild(div);
    return div;
}

function appendCitations(chatBox, citations) {
    if (!citations.length) return;

    const div = document.createElement("div");
    div.className = "citation-msg";

    citations.forEach((citation) => {
        const item = document.createElement("span");
        item.textContent = `${citation.source_id}: ${citation.filename}`;
        div.appendChild(item);
    });

    chatBox.appendChild(div);
}

async function sendMessage() {
    const input = document.getElementById("userInput");
    const chatBox = document.getElementById("chatBox");

    const message = input.value;
    if (!message) return;

    appendMessage(chatBox, "user", message);
    input.value = "";

    const loadingEl = appendLoading(chatBox);

    const response = await apiFetch("/chat", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            session_id: sessionId,
            message: message,
            safety_level: document.getElementById("safetyLevelInput").value,
            use_rag: document.getElementById("useRagInput").checked,
        }),
    });

    const data = await response.json();
    loadingEl.remove();

    appendMessage(chatBox, "bot", data.response || data.detail || "Request failed.");
    appendCitations(chatBox, data.citations || []);
    refreshSafetyDashboard();
    refreshAnalytics();
    refreshRagGovernance();
    refreshEnterpriseAnalytics();
    refreshAdminConsole();
    refreshConversations();
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function newChat() {
    sessionId = crypto.randomUUID();
    document.getElementById("chatBox").replaceChildren();
    setText("exportStatus", "New session started.");
    updateSessionLabel();
    refreshConversations();
    scrollToPanel("chatWorkspace");
    refreshSafetyDashboard();
    refreshAnalytics();
    refreshRagGovernance();
    refreshEnterpriseAnalytics();
    refreshAdminConsole();
}

async function exportConversation(format, targetSessionId = sessionId) {
    const response = await apiFetch(`/sessions/${targetSessionId}/export?format=${format}`);
    if (!response.ok) {
        const data = await response.json();
        setText("exportStatus", data.detail || "Export failed.");
        return;
    }

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `edtut-${targetSessionId}.${format}`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    setText("exportStatus", `${format.toUpperCase()} export ready.`);
}

async function refreshConversations() {
    if (!accessToken) return;

    const response = await apiFetch("/sessions");
    if (!response.ok) return;

    const conversations = await response.json();
    const list = document.getElementById("conversationList");
    list.replaceChildren();

    conversations.forEach((conversation) => {
        const item = document.createElement("div");
        item.className = conversation.session_id === sessionId
            ? "conversation-item active"
            : "conversation-item";

        const openButton = document.createElement("button");
        openButton.type = "button";
        openButton.className = "conversation-open";
        openButton.textContent = conversation.title || "New chat";
        openButton.title = "Open conversation";
        openButton.addEventListener("click", () => loadConversation(conversation.session_id));

        const actions = document.createElement("div");
        actions.className = "conversation-actions";

        const jsonButton = document.createElement("button");
        jsonButton.type = "button";
        jsonButton.textContent = "{}";
        jsonButton.title = "Export JSON";
        jsonButton.addEventListener("click", () => exportConversation("json", conversation.session_id));

        const txtButton = document.createElement("button");
        txtButton.type = "button";
        txtButton.textContent = "T";
        txtButton.title = "Export TXT";
        txtButton.addEventListener("click", () => exportConversation("txt", conversation.session_id));

        actions.appendChild(jsonButton);
        actions.appendChild(txtButton);
        item.appendChild(openButton);
        item.appendChild(actions);
        list.appendChild(item);
    });
}

async function loadConversation(targetSessionId) {
    const response = await apiFetch(`/sessions/${targetSessionId}`);
    if (!response.ok) return;

    const conversation = await response.json();
    sessionId = conversation.session_id;
    updateSessionLabel();

    const chatBox = document.getElementById("chatBox");
    chatBox.replaceChildren();
    conversation.messages.forEach((message) => {
        appendMessage(chatBox, message.role === "assistant" ? "bot" : "user", message.content);
    });
    chatBox.scrollTop = chatBox.scrollHeight;
    setText("exportStatus", `Loaded: ${conversation.title}`);
    refreshConversations();
    scrollToPanel("chatWorkspace");
}

async function refreshSafetyDashboard() {
    if (!accessToken) return;

    const safetyLevel = document.getElementById("safetyLevelInput").value;
    const response = await apiFetch(`/safety/dashboard?safety_level=${safetyLevel}`);
    if (!response.ok) return;

    const data = await response.json();
    setText("safeCount", data.safe_questions);
    setText("blockedCount", data.blocked_questions);
    setText("riskScore", data.latest_risk_score);
    setText("riskLevel", data.latest_risk_level);

    const riskBadge = document.getElementById("riskLevel");
    riskBadge.className = `badge ${riskBadgeClass(data.latest_risk_level)}`;

    const eventList = document.getElementById("safetyEvents");
    eventList.replaceChildren();

    data.recent_events.forEach((event) => {
        const item = document.createElement("div");
        item.className = "event-item";

        const title = document.createElement("strong");
        title.textContent = event.safe ? "Safe request" : `Blocked: ${event.reason}`;

        const meta = document.createElement("span");
        meta.textContent = `${event.safety_level} - ${event.risk_score}% - ${event.risk_level}`;

        item.appendChild(title);
        item.appendChild(meta);
        eventList.appendChild(item);
    });
}

async function uploadDocument() {
    const fileInput = document.getElementById("documentInput");
    if (!fileInput.files.length) {
        setText("documentStatus", "Choose a TXT, PDF, or DOCX file first.");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    showUploadProgress(5, "Preparing upload...");

    try {
        const data = await uploadWithProgress(formData);
        fileInput.value = "";
        showUploadProgress(100, "Ingestion complete.");
        setText("documentStatus", `${data.filename} indexed with ${data.chunk_count} chunks.`);
        refreshDocuments();
        refreshRagGovernance();
        refreshEnterpriseAnalytics();
        refreshAdminConsole();
        setTimeout(hideUploadProgress, 1200);
    } catch (error) {
        hideUploadProgress();
        setText("documentStatus", error.message || "Upload failed.");
    }
}

function uploadWithProgress(formData) {
    return new Promise((resolve, reject) => {
        const xhr = new XMLHttpRequest();
        xhr.open("POST", "/rag/documents");
        if (accessToken) {
            xhr.setRequestHeader("Authorization", `Bearer ${accessToken}`);
        }

        xhr.upload.addEventListener("progress", (event) => {
            if (!event.lengthComputable) return;
            const percentage = Math.max(5, Math.round((event.loaded / event.total) * 75));
            if (event.loaded >= event.total) {
                showUploadProgress(80, "Indexing document...");
                return;
            }
            showUploadProgress(percentage, `Uploading ${percentage}%...`);
        });

        xhr.addEventListener("load", () => {
            let data = {};
            try {
                data = JSON.parse(xhr.responseText || "{}");
            } catch (_error) {
                data = {};
            }
            if (xhr.status >= 200 && xhr.status < 300) {
                resolve(data);
                return;
            }
            reject(new Error(data.detail || "Upload failed."));
        });

        xhr.addEventListener("error", () => reject(new Error("Upload failed.")));
        xhr.addEventListener("loadend", () => {
            if (xhr.status >= 200 && xhr.status < 300) return;
            hideUploadProgress();
        });

        xhr.send(formData);
    });
}

function showUploadProgress(percentage, text) {
    document.getElementById("uploadProgressWrap").classList.remove("d-none");
    document.getElementById("uploadProgressBar").style.width = `${percentage}%`;
    setText("uploadProgressText", text);
}

function hideUploadProgress() {
    document.getElementById("uploadProgressWrap").classList.add("d-none");
    document.getElementById("uploadProgressBar").style.width = "0%";
}

function scrollToPanel(targetId) {
    const target = document.getElementById(targetId);
    if (!target) return;
    target.scrollIntoView({behavior: "smooth", block: "start"});
}

function activateNavButton(button) {
    document.querySelectorAll(".nav-item").forEach((item) => {
        item.classList.remove("active");
    });
    button.classList.add("active");
}

async function refreshDocuments() {
    if (!accessToken) return;

    const response = await apiFetch("/rag/documents");
    if (!response.ok) return;

    const documents = await response.json();
    const list = document.getElementById("documentList");
    list.replaceChildren();

    documents.forEach((doc) => {
        const item = document.createElement("div");
        item.className = "document-item";

        const title = document.createElement("strong");
        title.textContent = doc.filename;

        const meta = document.createElement("span");
        meta.textContent = `${doc.status} - ${doc.chunk_count} chunks`;

        const actions = document.createElement("div");
        actions.className = "document-actions";

        const viewButton = document.createElement("button");
        viewButton.type = "button";
        viewButton.className = "btn btn-outline-secondary btn-sm";
        viewButton.textContent = "Chunks";
        viewButton.addEventListener("click", () => viewDocumentChunks(doc.document_id));

        const reindexButton = document.createElement("button");
        reindexButton.type = "button";
        reindexButton.className = "btn btn-outline-primary btn-sm";
        reindexButton.textContent = "Reindex";
        reindexButton.addEventListener("click", () => reindexDocument(doc.document_id));

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.className = "btn btn-outline-danger btn-sm";
        deleteButton.textContent = "Delete";
        deleteButton.addEventListener("click", () => deleteDocument(doc.document_id));

        actions.appendChild(viewButton);
        actions.appendChild(reindexButton);
        actions.appendChild(deleteButton);
        item.appendChild(title);
        item.appendChild(meta);
        item.appendChild(actions);
        list.appendChild(item);
    });
}

async function viewDocumentChunks(documentId) {
    const response = await apiFetch(`/rag/documents/${documentId}/chunks`);
    const resultList = document.getElementById("ragResults");
    resultList.replaceChildren();

    if (!response.ok) {
        const data = await response.json();
        setText("documentStatus", data.detail || "Could not load chunks.");
        return;
    }

    const chunks = await response.json();
    setText("documentStatus", `${chunks.length} indexed chunks.`);
    chunks.slice(0, 5).forEach((chunk) => {
        const item = document.createElement("div");
        item.className = "event-item";

        const title = document.createElement("strong");
        title.textContent = `${chunk.filename} - chunk ${chunk.chunk_index + 1}`;

        const text = document.createElement("span");
        text.textContent = chunk.text;

        item.appendChild(title);
        item.appendChild(text);
        resultList.appendChild(item);
    });
}

async function reindexDocument(documentId) {
    setText("documentStatus", "Re-indexing document...");
    const response = await apiFetch(`/rag/documents/${documentId}/reindex`, {
        method: "POST",
    });
    const data = await response.json();
    if (!response.ok) {
        setText("documentStatus", data.detail || "Re-index failed.");
        return;
    }
    setText("documentStatus", `${data.filename} re-indexed with ${data.chunk_count} chunks.`);
    refreshDocuments();
    refreshRagGovernance();
    refreshEnterpriseAnalytics();
    refreshAdminConsole();
}

async function deleteDocument(documentId) {
    const response = await apiFetch(`/rag/documents/${documentId}`, {
        method: "DELETE",
    });
    const data = await response.json();
    if (!response.ok) {
        setText("documentStatus", data.detail || "Delete failed.");
        return;
    }
    document.getElementById("ragResults").replaceChildren();
    setText("documentStatus", data.message);
    refreshDocuments();
    refreshRagGovernance();
    refreshEnterpriseAnalytics();
    refreshAdminConsole();
}

async function searchDocuments() {
    const input = document.getElementById("ragQueryInput");
    const query = input.value.trim();
    if (!query) return;

    const response = await apiFetch("/rag/search", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({query: query}),
    });

    const data = await response.json();
    const resultList = document.getElementById("ragResults");
    resultList.replaceChildren();

    if (!response.ok) {
        setText("documentStatus", data.detail || "Search failed.");
        return;
    }

    setText("documentStatus", `${data.results.length} matching chunks.`);
    data.results.forEach((result) => {
        const item = document.createElement("div");
        item.className = "event-item";

        const title = document.createElement("strong");
        title.textContent = result.filename;

        const meta = document.createElement("span");
        meta.textContent = `${Math.round(result.score * 100)}% - chunk ${result.chunk_index + 1}`;

        const text = document.createElement("span");
        text.textContent = result.text;

        item.appendChild(title);
        item.appendChild(meta);
        item.appendChild(text);
        resultList.appendChild(item);
    });
}

function riskBadgeClass(riskLevel) {
    if (riskLevel === "critical") return "text-bg-danger";
    if (riskLevel === "high") return "text-bg-warning";
    if (riskLevel === "medium") return "text-bg-info";
    return "text-bg-success";
}

async function refreshAnalytics() {
    if (!accessToken) return;

    const response = await apiFetch("/analytics/dashboard?days=14");
    if (!response.ok) return;

    const data = await response.json();
    const metrics = data.learning_metrics;
    setText("analyticsQuestions", metrics.questions_asked);
    setText("analyticsSessions", metrics.active_sessions);
    setText("analyticsAvgWords", metrics.average_question_words);

    const topicList = document.getElementById("topicList");
    topicList.replaceChildren();
    data.topic_tracking.top_topics.forEach((topic) => {
        const chip = document.createElement("span");
        chip.className = "topic-chip";
        chip.textContent = `${topic.topic} ${topic.count}`;
        topicList.appendChild(chip);
    });

    const trendList = document.getElementById("usageTrendList");
    trendList.replaceChildren();
    data.usage_trends.slice(-7).forEach((trend) => {
        const row = document.createElement("div");
        row.className = "trend-row";

        const day = document.createElement("span");
        day.textContent = trend.date.slice(5);

        const count = document.createElement("strong");
        count.textContent = `${trend.questions} q / ${trend.blocked} blocked`;

        row.appendChild(day);
        row.appendChild(count);
        trendList.appendChild(row);
    });

    const auditBox = document.getElementById("analyticsAudit");
    auditBox.replaceChildren();
    const auditTitle = document.createElement("strong");
    auditTitle.textContent = "Audit summary";
    const auditMeta = document.createElement("span");
    auditMeta.textContent = `${data.audit_dashboard.total_events} events - ${data.audit_dashboard.blocked_events} blocked`;
    auditBox.appendChild(auditTitle);
    auditBox.appendChild(auditMeta);
}

async function refreshRagGovernance() {
    if (!accessToken) return;

    const response = await apiFetch("/rag/governance/dashboard");
    if (!response.ok) return;

    const data = await response.json();
    setText("ragIndexedCount", data.indexed_documents);
    setText("ragQuarantineCount", data.quarantined_documents);
    setText("ragRetrievalCount", data.retrieval_events);

    const eventList = document.getElementById("ragGovernanceEvents");
    eventList.replaceChildren();
    data.recent_events.forEach((event) => {
        const item = document.createElement("div");
        item.className = "event-item";

        const title = document.createElement("strong");
        title.textContent = event.event_type;

        const meta = document.createElement("span");
        meta.textContent = event.safe ? "safe" : `blocked: ${event.reason}`;

        item.appendChild(title);
        item.appendChild(meta);
        eventList.appendChild(item);
    });
}

async function refreshEnterpriseAnalytics() {
    if (!accessToken) return;

    const response = await apiFetch("/analytics/enterprise/dashboard?days=30");
    if (!response.ok) return;

    const data = await response.json();
    setText("enterpriseDocs", data.overview.documents);
    setText("enterpriseRetrievals", data.rag_usage.retrievals);
    setText("enterpriseCost", `$${data.cost_and_tokens.estimated_cost_usd}`);

    const topicList = document.getElementById("enterpriseTopics");
    topicList.replaceChildren();
    data.topic_trends.slice(-6).forEach((trend) => {
        const row = document.createElement("div");
        row.className = "trend-row";

        const label = document.createElement("span");
        label.textContent = `${trend.date.slice(5)} ${trend.topic}`;

        const count = document.createElement("strong");
        count.textContent = trend.count;

        row.appendChild(label);
        row.appendChild(count);
        topicList.appendChild(row);
    });

    const documentList = document.getElementById("enterpriseDocuments");
    documentList.replaceChildren();
    data.document_usage.documents.slice(0, 5).forEach((doc) => {
        const item = document.createElement("div");
        item.className = "document-item";

        const title = document.createElement("strong");
        title.textContent = doc.filename;

        const meta = document.createElement("span");
        meta.textContent = `${doc.status} - ${doc.chunk_count} chunks - ${doc.retrievals} uses`;

        item.appendChild(title);
        item.appendChild(meta);
        documentList.appendChild(item);
    });
}

async function refreshAdminConsole() {
    if (!accessToken || !currentProfile || currentProfile.role !== "admin") return;

    const summaryResponse = await apiFetch("/admin/summary?days=30");
    if (!summaryResponse.ok) return;

    const summary = await summaryResponse.json();
    setText("adminUsersCount", summary.overview.users);
    setText("adminDocsCount", summary.overview.documents);
    setText("adminBlockedCount", summary.overview.blocked_safety_events);

    const storageBox = document.getElementById("adminStorageBox");
    storageBox.replaceChildren();
    const storageTitle = document.createElement("strong");
    storageTitle.textContent = `${summary.storage.backend} storage`;
    const storageMeta = document.createElement("span");
    storageMeta.textContent = `${summary.storage.upload_path} - retention ${summary.storage.retention_days} days`;
    storageBox.appendChild(storageTitle);
    storageBox.appendChild(storageMeta);

    const usersResponse = await apiFetch("/admin/users?limit=8");
    if (usersResponse.ok) {
        const users = await usersResponse.json();
        const usersList = document.getElementById("adminUsersList");
        usersList.replaceChildren();
        users.forEach((user) => {
            const item = document.createElement("div");
            item.className = "document-item";

            const title = document.createElement("strong");
            title.textContent = user.email;

            const meta = document.createElement("span");
            meta.textContent = `${user.role} - ${user.full_name || "No name"}`;

            item.appendChild(title);
            item.appendChild(meta);
            usersList.appendChild(item);
        });
    }

    const documentsResponse = await apiFetch("/admin/documents?limit=8");
    if (documentsResponse.ok) {
        const documents = await documentsResponse.json();
        const documentList = document.getElementById("adminDocumentsList");
        documentList.replaceChildren();
        documents.forEach((doc) => {
            const item = document.createElement("div");
            item.className = "document-item";

            const title = document.createElement("strong");
            title.textContent = doc.filename;

            const meta = document.createElement("span");
            meta.textContent = `${doc.user_email} - ${doc.status} - ${doc.chunk_count} chunks`;

            item.appendChild(title);
            item.appendChild(meta);
            documentList.appendChild(item);
        });
    }
}

async function exportEnterpriseCsv() {
    const response = await apiFetch("/analytics/enterprise/export?format=csv&days=30");
    if (!response.ok) return;

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "enterprise-analytics.csv";
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
}

document.getElementById("registerButton").addEventListener("click", register);
document.getElementById("loginButton").addEventListener("click", login);
document.getElementById("logoutButton").addEventListener("click", logout);
document.getElementById("sendButton").addEventListener("click", sendMessage);
document.getElementById("newChatButton").addEventListener("click", newChat);
document.getElementById("resetHeaderButton").addEventListener("click", newChat);
document.getElementById("panelExportJsonButton").addEventListener("click", () => exportConversation("json"));
document.getElementById("panelExportTxtButton").addEventListener("click", () => exportConversation("txt"));
document.getElementById("uploadDocumentButton").addEventListener("click", uploadDocument);
document.getElementById("ragSearchButton").addEventListener("click", searchDocuments);
document.getElementById("enterpriseCsvButton").addEventListener("click", exportEnterpriseCsv);
document.getElementById("adminRefreshButton").addEventListener("click", refreshAdminConsole);
document.getElementById("safetyLevelInput").addEventListener("change", () => {
    updateSafetyModeHint();
    refreshSafetyDashboard();
});
document.querySelectorAll(".nav-item[data-target]").forEach((button) => {
    button.addEventListener("click", () => {
        activateNavButton(button);
        scrollToPanel(button.dataset.target);
    });
});
document.getElementById("userInput").addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        sendMessage();
    }
});

updateSafetyModeHint();
loadProfile();
