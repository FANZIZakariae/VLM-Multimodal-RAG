const sampleFiles = [
  {
    name: "car-door-photo.jpg",
    type: "JPG",
    detail: "1536 × 1024 · phone photo",
  },
  {
    name: "car_insurance_policy.pdf",
    type: "PDF",
    detail: "16 pages · insurance policy",
  },
  {
    name: "repair_quote.pdf",
    type: "PDF",
    detail: "2 pages · garage quote",
  },
];

const sourceCatalog = {
  photo: {
    title: "car-door-photo.jpg",
    label: "Visual analysis · Image",
    distance: "0.132",
    tags: ["Image", "Vision analysis", "Visual supplied to VLM"],
    excerpt:
      "A blue car is parked on a flat surface, seen from the side. There is one dent with a zigzag crack in the paint in the middle of the door area. The windows, the wheels and the rest of the body look undamaged. No other vehicle is visible.",
    visual: true,
  },
  cover: {
    title: "car_insurance_policy.pdf",
    label: "Page 12 · Parked vehicles",
    distance: "0.176",
    tags: ["PDF page", "Page 12", "Extracted text"],
    excerpt:
      "Damage while the car is parked is covered, including when the other driver is unknown. The policyholder pays the first 300 of each claim. The insurer pays the rest, up to the value of the car.",
    pdfPage: "cover",
  },
  claim: {
    title: "car_insurance_policy.pdf",
    label: "Page 14 · How to claim",
    distance: "0.204",
    tags: ["PDF page", "Page 14", "Extracted text"],
    excerpt:
      "Report the damage within 5 days. Send at least one photo and a written repair quote. Wait for written approval before the repair starts: work done without approval may not be paid back.",
    pdfPage: "claim",
  },
  quote: {
    title: "repair_quote.pdf",
    label: "Page 1 · Repair quote",
    distance: "0.229",
    tags: ["PDF page", "Page 1", "Extracted table"],
    excerpt:
      "Quote of 14 May 2026. Dent repair on the door: 460.00. Paint: 240.00. Checks and cleaning: 80.00. Total: 780.00. The quote is valid for 30 days.",
    pdfPage: "quote",
  },
};

const responses = {
  covered: {
    html:
      "<strong>Yes, it is covered.</strong> Your photo shows a dent in the door of a parked car [1], and your policy covers damage while the car is parked, even when the other driver is unknown [2]. <strong>You pay the first 300</strong> and the insurer pays the rest.",
    sources: ["photo", "cover"],
  },
  describeImage: {
    html:
      "The photo shows a <strong>blue parked car with one dent in the door</strong> and a zigzag crack in the paint. The windows, the wheels and the rest of the body look undamaged, and no other vehicle is visible. [1]",
    sources: ["photo"],
  },
  steps: {
    html:
      "First, <strong>report the damage within 5 days</strong>. Send your photo and the repair quote with it: you already have both. Then <strong>wait for written approval before the repair starts</strong>, because work done without approval may not be paid back. [1] [2] [3]",
    sources: ["claim", "photo", "quote"],
  },
  cost: {
    html:
      "The garage quote is <strong>780.00</strong> in total [1]. Your policy says you pay the first 300 [2], so <strong>you would pay 300.00 and the insurer 480.00</strong>.",
    sources: ["quote", "cover"],
  },
  readPdf: {
    html:
      "Page 12 says that <strong>damage while the car is parked is covered</strong>, including when the other driver is unknown, and that you pay the first 300 of each claim. Page 14 asks you to report the damage within 5 days, with a photo and a repair quote, and to wait for written approval before the repair. [1] [2]",
    sources: ["cover", "claim"],
  },
  french: {
    html:
      "La photo montre <strong>une bosse sur la portière d’une voiture en stationnement</strong>. Le contrat couvre ce dommage, même si l’autre conducteur est inconnu : <strong>vous payez les 300 premiers</strong>, l’assureur paie le reste. Il faut déclarer le dommage sous 5 jours et attendre un accord écrit avant la réparation. [1] [2] [3]",
    sources: ["photo", "cover", "claim"],
  },
  unsupported: {
    html:
      "Your documents do not contain enough information to answer that question. Try asking <strong>is the damage on my car covered?</strong>, <strong>how much would I pay?</strong> or <strong>what should I do first?</strong>",
    sources: [],
  },
  custom: {
    html:
      "This GitHub Pages demonstration can display the interaction flow, but it intentionally does not read custom file contents. Reload the synthetic sample set to try the pre-scripted grounded answers. The real Python application performs document ingestion, retrieval, and multimodal inference.",
    sources: [],
  },
};

const state = {
  files: [...sampleFiles],
  sampleMode: true,
  indexed: false,
  processing: false,
  activeView: "chat",
  toastTimer: null,
};

const elements = {
  provider: document.querySelector("#provider"),
  modelName: document.querySelector("#model-name"),
  providerNote: document.querySelector("#provider-note"),
  fileInput: document.querySelector("#file-input"),
  uploadZone: document.querySelector("#upload-zone"),
  fileList: document.querySelector("#file-list"),
  sampleButton: document.querySelector("#sample-button"),
  processButton: document.querySelector("#process-button"),
  heroProcessButton: document.querySelector("#hero-process-button"),
  heroArchitectureButton: document.querySelector("#hero-architecture-button"),
  knowledgeScene: document.querySelector("#knowledge-scene"),
  sceneTilt: document.querySelector("#scene-tilt"),
  clearButton: document.querySelector("#clear-button"),
  indexStatus: document.querySelector("#index-status"),
  indexStatusLabel: document.querySelector("#index-status-label"),
  appState: document.querySelector("#app-state"),
  appStateLabel: document.querySelector("#app-state-label"),
  intro: document.querySelector("#intro-section"),
  processingPanel: document.querySelector("#processing-panel"),
  processingTitle: document.querySelector("#processing-title"),
  processingPercent: document.querySelector("#processing-percent"),
  progressBar: document.querySelector("#progress-bar"),
  progressTrack: document.querySelector(".progress-track"),
  processingSteps: [...document.querySelectorAll("#processing-steps li")],
  chatSection: document.querySelector("#chat-section"),
  messages: document.querySelector("#messages"),
  chatForm: document.querySelector("#chat-form"),
  questionInput: document.querySelector("#question-input"),
  sendButton: document.querySelector("#send-button"),
  toast: document.querySelector("#toast"),
  mobileMenu: document.querySelector("#mobile-menu"),
  sidebar: document.querySelector(".sidebar"),
  mainPanel: document.querySelector("#main-content"),
  viewTabs: [...document.querySelectorAll("[data-view]")],
  chatView: document.querySelector("#chat-view"),
  architectureView: document.querySelector("#architecture-view"),
  chatComposer: document.querySelector("#chat-form"),
  graphShell: document.querySelector("#architecture-graph"),
  graphViewport: document.querySelector("#graph-viewport"),
  graphSpace: document.querySelector("#graph-space"),
  graphStage: document.querySelector("#graph-stage"),
  graphStatus: document.querySelector("#graph-status"),
  graphRun: document.querySelector("#graph-run"),
  graphFit: document.querySelector("#graph-fit"),
  graphZoomIn: document.querySelector("#graph-zoom-in"),
  graphZoomOut: document.querySelector("#graph-zoom-out"),
  graphZoomLabel: document.querySelector("#graph-zoom-label"),
  graphNodes: [...document.querySelectorAll("[data-node]")],
  graphEdges: [...document.querySelectorAll(".graph-edge")],
  graphTechButtons: [...document.querySelectorAll("[data-focus-node]")],
  sourceDialog: document.querySelector("#source-dialog"),
  sourceDialogTitle: document.querySelector("#source-dialog-title"),
  dialogBody: document.querySelector("#dialog-body"),
  closeDialog: document.querySelector("#close-dialog"),
  aboutDialog: document.querySelector("#about-dialog"),
  aboutDemoButton: document.querySelector("#about-demo-button"),
  closeAboutDialog: document.querySelector("#close-about-dialog"),
};

const wait = (milliseconds) =>
  new Promise((resolve) => window.setTimeout(resolve, milliseconds));

function escapeText(value) {
  const node = document.createElement("span");
  node.textContent = String(value);
  return node.innerHTML;
}

function formatBytes(bytes) {
  if (!Number.isFinite(bytes) || bytes <= 0) return "0 KB";
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function fileExtension(name) {
  const extension = name.includes(".") ? name.split(".").pop() : "FILE";
  return extension.slice(0, 4).toUpperCase();
}

function renderFiles() {
  elements.fileList.replaceChildren();

  state.files.forEach((file) => {
    const item = document.createElement("li");
    item.className = "file-item";

    const type = document.createElement("span");
    type.className = "file-type";
    type.textContent = file.type;

    const details = document.createElement("div");
    details.className = "file-details";
    const name = document.createElement("strong");
    name.textContent = file.name;
    const detail = document.createElement("span");
    detail.textContent = file.detail;
    details.append(name, detail);

    const ready = document.createElement("span");
    ready.className = "file-ready";
    ready.setAttribute("aria-label", "Ready");
    ready.innerHTML =
      '<svg aria-hidden="true" viewBox="0 0 16 16"><path d="m3.5 8 3 3 6-6"/></svg>';

    item.append(type, details, ready);
    elements.fileList.append(item);
  });

  const count = state.files.length;
  elements.processButton.disabled = count === 0 || state.processing;
  elements.heroProcessButton.disabled = count === 0 || state.processing;
  elements.indexStatusLabel.textContent = count
    ? `${count} ${state.sampleMode ? "sample " : ""}file${count === 1 ? "" : "s"} selected`
    : "No files selected";
  elements.indexStatus.classList.remove("ready");
}

function setProvider() {
  const isGemini = elements.provider.value === "gemini";
  elements.modelName.textContent = isGemini ? "gemini-2.5-flash-lite" : "qwen3-vl:2b";
  elements.graphShell.dataset.provider = elements.provider.value;
  elements.providerNote.textContent = isGemini
    ? "Gemini is represented only; this page contains no API key or network call."
    : "Local inference is represented in this static walkthrough.";
  showToast(
    isGemini
      ? "Gemini mode selected for presentation only—no API call will be made."
      : "Local Ollama architecture selected for presentation."
  );
}

function loadSamples({ announce = true } = {}) {
  state.files = [...sampleFiles];
  state.sampleMode = true;
  resetIndexState({ keepFiles: true });
  renderFiles();
  if (announce) {
    showToast("Synthetic sample set loaded. Select “Process documents” to continue.");
  }
}

function handleFiles(fileList) {
  const accepted = [...fileList].filter((file) =>
    /\.(txt|md|docx|pdf|png|jpe?g)$/i.test(file.name)
  );
  if (!accepted.length) {
    showToast("Choose a supported PDF, DOCX, TXT, PNG, or JPG file.");
    return;
  }

  state.files = accepted.map((file) => ({
    name: file.name,
    type: fileExtension(file.name),
    detail: `${formatBytes(file.size)} · filename preview only`,
  }));
  state.sampleMode = false;
  resetIndexState({ keepFiles: true });
  renderFiles();
  showToast(
    "For privacy, this static demo keeps only the filenames and does not read file contents."
  );
}

function resetIndexState({ keepFiles = false } = {}) {
  state.processing = false;
  state.indexed = false;
  elements.mainPanel.classList.remove("processing-active", "indexed-mode");
  if (!keepFiles) {
    state.files = [];
    state.sampleMode = false;
  }

  elements.processingPanel.hidden = true;
  elements.intro.hidden = false;
  elements.chatSection.hidden = true;
  elements.messages.replaceChildren();
  elements.questionInput.value = "";
  elements.questionInput.disabled = true;
  elements.sendButton.disabled = true;
  elements.questionInput.placeholder = "Index the sample documents to start asking questions";
  elements.indexStatus.classList.remove("ready");
  elements.appState.classList.remove("ready");
  elements.appStateLabel.textContent = state.files.length ? "Ready to index" : "No documents";
  elements.processButton.classList.remove("loading");
  elements.processButton.querySelector(".button-label").textContent = "Process documents";
  elements.heroProcessButton.querySelector("span").textContent = "Launch the investigation";
}

function updateProgress(step, percent, label) {
  elements.processingTitle.textContent = label;
  elements.processingPercent.textContent = `${percent}%`;
  elements.progressBar.style.width = `${percent}%`;
  elements.progressTrack.setAttribute("aria-valuenow", String(percent));

  elements.processingSteps.forEach((item, index) => {
    item.classList.toggle("active", index === step);
    item.classList.toggle("complete", index < step);
  });
}

async function processDocuments() {
  if (state.processing || !state.files.length) return;

  state.processing = true;
  state.indexed = false;
  elements.mainPanel.classList.add("processing-active");
  elements.mainPanel.classList.remove("indexed-mode");
  elements.messages.replaceChildren();
  elements.questionInput.disabled = true;
  elements.sendButton.disabled = true;
  elements.processButton.disabled = true;
  elements.processButton.setAttribute("aria-busy", "true");
  elements.heroProcessButton.disabled = true;
  elements.heroProcessButton.querySelector("span").textContent = "Analyzing evidence";
  elements.processButton.classList.add("loading");
  elements.processButton.querySelector(".button-label").textContent = "Processing";
  elements.indexStatus.classList.remove("ready");
  elements.appState.classList.remove("ready");
  elements.appStateLabel.textContent = "Processing documents";
  elements.processingPanel.hidden = false;
  elements.intro.hidden = true;
  elements.chatSection.hidden = true;
  elements.processingPanel.scrollIntoView({ behavior: "smooth", block: "center" });

  const stages = [
    [0, 12, "Reading selected documents…"],
    [0, 27, `Extracted ${state.sampleMode ? 19 : state.files.length + 2} document sections`],
    [1, 45, "Looking at the car photo and the PDF pages…"],
    [1, 61, "Visual descriptions ready"],
    [2, 76, "Splitting content into retrieval chunks…"],
    [3, 90, "Loading multilingual embeddings…"],
    [3, 100, "Knowledge base ready"],
  ];

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const stageDelay = reducedMotion ? 25 : 410;

  for (const [step, percent, label] of stages) {
    updateProgress(step, percent, label);
    await wait(stageDelay);
  }

  state.processing = false;
  state.indexed = true;
  elements.mainPanel.classList.remove("processing-active");
  elements.mainPanel.classList.add("indexed-mode");
  elements.processButton.removeAttribute("aria-busy");
  elements.processButton.classList.remove("loading");
  elements.processButton.querySelector(".button-label").textContent = "Rebuild index";
  elements.processButton.disabled = false;
  elements.heroProcessButton.disabled = false;
  elements.heroProcessButton.querySelector("span").textContent = "Rebuild the investigation";
  elements.indexStatus.classList.add("ready");
  elements.indexStatusLabel.textContent = state.sampleMode
    ? "26 chunks · index ready"
    : `${state.files.length} file shell${state.files.length === 1 ? "" : "s"} · demo ready`;
  elements.appState.classList.add("ready");
  elements.appStateLabel.textContent = "Knowledge base ready";
  elements.questionInput.disabled = false;
  elements.sendButton.disabled = false;
  elements.questionInput.placeholder = state.sampleMode
    ? "Ask a question about the indexed documents"
    : "Ask about this static demonstration";

  await wait(reducedMotion ? 20 : 260);
  elements.processingPanel.hidden = true;
  elements.chatSection.hidden = false;
  addAssistantWelcome();
  showToast(
    state.sampleMode
      ? "Knowledge base ready: 26 retrieval chunks indexed."
      : "Interaction shell ready. Custom file contents were not read."
  );
  elements.questionInput.focus({ preventScroll: true });
  document.querySelector("#chat-section").scrollIntoView({ behavior: "smooth", block: "start" });
}

function iconMarkup(role) {
  if (role === "user") {
    return '<svg aria-hidden="true" viewBox="0 0 20 20"><circle cx="10" cy="7" r="3"/><path d="M4.5 17c.5-3.3 2.4-5 5.5-5s5 1.7 5.5 5"/></svg>';
  }
  return '<svg aria-hidden="true" viewBox="0 0 20 20"><path d="M10 2.5a6 6 0 0 0-6 6V11a3.5 3.5 0 0 0 3.5 3.5h.8L10 17l1.7-2.5h.8A3.5 3.5 0 0 0 16 11V8.5a6 6 0 0 0-6-6Z"/><path d="M7.5 9h.01M12.5 9h.01M8 11.5h4"/></svg>';
}

function addMessage(role, html, { thinking = false } = {}) {
  const wrapper = document.createElement("article");
  wrapper.className = `message ${role}`;

  const meta = document.createElement("div");
  meta.className = "message-meta";
  const avatar = document.createElement("span");
  avatar.className = "message-avatar";
  avatar.innerHTML = iconMarkup(role);
  const label = document.createElement("span");
  label.textContent = role === "user" ? "You" : "RAG assistant";
  meta.append(avatar, label);

  const bubble = document.createElement("div");
  bubble.className = `message-bubble${thinking ? " thinking-bubble" : ""}`;
  if (thinking) {
    bubble.setAttribute("aria-label", "Retrieving sources and preparing answer");
    bubble.innerHTML = "<i></i><i></i><i></i>";
  } else {
    bubble.innerHTML = `<p>${html}</p>`;
  }

  wrapper.append(meta, bubble);
  elements.messages.append(wrapper);
  return wrapper;
}

function addAssistantWelcome() {
  const copy = state.sampleMode
    ? "Your files are ready: a photo of a dented car door, an insurance policy and a repair quote. Ask me, for example: is the damage on my car covered?"
    : "The interaction shell is ready. Because this is a static GitHub Pages demo, custom file contents were not read. Reload the synthetic samples for grounded example answers.";
  addMessage("assistant", copy);
}

function getResponse(question) {
  if (!state.sampleMode) return responses.custom;

  const normalized = question.toLocaleLowerCase();
  const has = (...words) => words.some((word) => normalized.includes(word));

  if (has("français", "francais", "résume", "resume", "voiture", "couvert", "assurance", "photo montre")) {
    return responses.french;
  }
  if (has("how much", "cost", "price", "quote", "total", "deductible", "excess", "do i pay", "i pay", "would i pay", "300", "780")) {
    return responses.cost;
  }
  if (has("first", "should i", "next", "how do i", "claim", "report", "steps", "deadline", "how long", "days", "approval", "repair")) {
    return responses.steps;
  }
  if (has("cover", "insured", "insurance pay", "insurer pay")) {
    return responses.covered;
  }
  if (has("image", "photo", "picture", "see ", "visual", "describe", "look")) {
    return responses.describeImage;
  }
  if (has("pdf", "policy", "contract", "page", "say", "rule", "parked")) {
    return responses.readPdf;
  }
  if (has("damage", "dent", "door", "scratch", "car", "insur")) {
    return responses.covered;
  }
  return responses.unsupported;
}

function buildSourceBlock(sourceIds) {
  if (!sourceIds.length) return null;

  const details = document.createElement("details");
  details.className = "source-block";

  const summary = document.createElement("summary");
  summary.innerHTML = `
    <span class="source-summary-label">
      <svg aria-hidden="true" viewBox="0 0 20 20"><path d="M4 2.5h8l4 4v11H4zM12 2.5v4h4"/></svg>
      Sources (${sourceIds.length})
    </span>
    <svg class="source-chevron" aria-hidden="true" viewBox="0 0 20 20"><path d="m6 8 4 4 4-4"/></svg>
  `;

  const list = document.createElement("div");
  list.className = "source-list";

  sourceIds.forEach((sourceId, index) => {
    const source = sourceCatalog[sourceId];
    const button = document.createElement("button");
    button.type = "button";
    button.className = "source-card";
    button.dataset.source = sourceId;
    button.innerHTML = `
      <span class="source-number">0${index + 1}</span>
      <span class="source-card-copy">
        <strong>${escapeText(source.title)}</strong>
        <span>${escapeText(source.label)}</span>
      </span>
      <span class="source-distance">d ${source.distance}</span>
    `;
    button.addEventListener("click", () => openSource(sourceId));
    list.append(button);
  });

  details.append(summary, list);
  return details;
}

async function askQuestion(question) {
  const cleanQuestion = question.trim();
  if (!cleanQuestion || !state.indexed || state.processing) return;

  elements.questionInput.value = "";
  elements.questionInput.disabled = true;
  elements.sendButton.disabled = true;

  addMessage("user", escapeText(cleanQuestion));
  const thinking = addMessage("assistant", "", { thinking: true });
  thinking.scrollIntoView({ behavior: "smooth", block: "nearest" });

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  await wait(reducedMotion ? 20 : 720);

  const response = getResponse(cleanQuestion);
  thinking.remove();
  const answer = addMessage("assistant", response.html);
  const sourceBlock = buildSourceBlock(response.sources);
  if (sourceBlock) answer.append(sourceBlock);

  elements.questionInput.disabled = false;
  elements.sendButton.disabled = false;
  elements.questionInput.focus({ preventScroll: true });
  answer.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function imageMarkup() {
  return `
    <figure class="inspection-visual">
      <img src="./assets/car-door-photo.jpg" alt="Drawing used as a sample photo: a blue parked car, seen from the side, with a dent and a zigzag crack in the door." />
      <figcaption>
        <span><i class="evidence-dot alert"></i> Dent in the door</span>
        <span><i class="evidence-dot"></i> Cracked paint</span>
        <span><i class="evidence-dot gauge"></i> Windows and wheels intact</span>
      </figcaption>
    </figure>
  `;
}

function pdfMarkup(pageType) {
  const pages = {
    cover: {
      page: "12 / 16",
      sender: "Car insurance policy",
      heading: "Parked vehicles",
      code: "CAR-4471",
      rows: [
        ["Covered", "Damage while the car is parked"],
        ["Other driver", "Covered, even if unknown"],
        ["You pay", "The first 300 of each claim"],
        ["Insurer pays", "The rest, up to the value of the car"],
      ],
    },
    claim: {
      page: "14 / 16",
      sender: "Car insurance policy",
      heading: "How to claim",
      code: "CAR-4471",
      rows: [
        ["01", "Report the damage within 5 days"],
        ["02", "Send at least one photo"],
        ["03", "Send a written repair quote"],
        ["04", "Wait for written approval"],
        ["05", "Then start the repair"],
      ],
    },
    quote: {
      page: "01 / 02",
      sender: "Garage",
      heading: "Repair quote",
      code: "Q-2026-118",
      rows: [
        ["Dent repair", "460.00"],
        ["Paint", "240.00"],
        ["Checks and cleaning", "80.00"],
        ["Total", "780.00"],
        ["Date", "14 May 2026 · valid 30 days"],
      ],
    },
  };
  const page = pages[pageType];
  return `
    <div class="pdf-preview" aria-label="Preview of ${escapeText(page.heading)}, page ${escapeText(page.page)}">
      <div class="pdf-toolbar">
        <span class="pdf-badge">PDF</span>
        <span>Page ${escapeText(page.page)}</span>
      </div>
      <div class="pdf-sheet">
        <div class="pdf-sheet-head">
          <div><span>${escapeText(page.sender)}</span><strong>${escapeText(page.heading)}</strong></div>
          <b>${escapeText(page.code)}</b>
        </div>
        <div class="pdf-rule"></div>
        <div class="pdf-table">
          ${page.rows
            .map(
              ([label, value]) =>
                `<div><span>${escapeText(label)}</span><strong>${escapeText(value)}</strong></div>`
            )
            .join("")}
        </div>
        <div class="pdf-signoff">Invented sample document · no real person or company</div>
      </div>
    </div>
  `;
}

function openSource(sourceId) {
  const source = sourceCatalog[sourceId];
  elements.sourceDialogTitle.textContent = source.title;
  elements.dialogBody.innerHTML = `
    <div class="source-metadata">
      ${source.tags.map((tag) => `<span>${escapeText(tag)}</span>`).join("")}
      <span>FAISS distance · ${source.distance}</span>
    </div>
    <div class="source-excerpt">${escapeText(source.excerpt)}</div>
    ${source.visual ? imageMarkup() : ""}
    ${source.pdfPage ? pdfMarkup(source.pdfPage) : ""}
  `;
  elements.sourceDialog.showModal();
}

function showToast(message) {
  window.clearTimeout(state.toastTimer);
  elements.toast.textContent = message;
  elements.toast.classList.add("visible");
  state.toastTimer = window.setTimeout(() => {
    elements.toast.classList.remove("visible");
  }, 3300);
}

function closeMobileSidebar() {
  elements.sidebar.classList.remove("open");
  elements.mobileMenu.setAttribute("aria-expanded", "false");
}

function restoreChatTopbarState() {
  elements.appState.classList.toggle("ready", state.indexed);
  if (state.processing) {
    elements.appStateLabel.textContent = "Processing documents";
  } else if (state.indexed) {
    elements.appStateLabel.textContent = "Knowledge base ready";
  } else if (state.files.length) {
    elements.appStateLabel.textContent = "Ready to index";
  } else {
    elements.appStateLabel.textContent = "No documents";
  }
}

const GRAPH_WIDTH = 1460;
const GRAPH_HEIGHT = 720;
let graphScale = 1;
let graphRunToken = 0;
let graphHasFitted = false;
let graphAutoFit = true;

function updateGraphScale(nextScale, { keepCenter = true } = {}) {
  const viewport = elements.graphViewport;
  const previousScale = graphScale;
  const centerX = (viewport.scrollLeft + viewport.clientWidth / 2) / previousScale;
  const centerY = (viewport.scrollTop + viewport.clientHeight / 2) / previousScale;

  graphScale = Math.min(1.25, Math.max(0.48, nextScale));
  elements.graphStage.style.transform = `scale(${graphScale})`;
  elements.graphSpace.style.width = `${Math.round(GRAPH_WIDTH * graphScale)}px`;
  elements.graphSpace.style.height = `${Math.round(GRAPH_HEIGHT * graphScale)}px`;
  elements.graphZoomLabel.textContent = `${Math.round(graphScale * 100)}%`;

  if (keepCenter) {
    viewport.scrollLeft = centerX * graphScale - viewport.clientWidth / 2;
    viewport.scrollTop = centerY * graphScale - viewport.clientHeight / 2;
  }
}

function fitGraph() {
  const viewport = elements.graphViewport;
  const availableWidth = Math.max(1, viewport.clientWidth - 26);
  const availableHeight = Math.max(1, viewport.clientHeight - 22);
  const fitScale = Math.min(1, availableWidth / GRAPH_WIDTH, availableHeight / GRAPH_HEIGHT);
  updateGraphScale(fitScale, { keepCenter: false });
  viewport.scrollLeft = 0;
  viewport.scrollTop = 0;
  graphHasFitted = true;
}

function clearGraphHighlights({ keepSelection = false } = {}) {
  elements.graphNodes.forEach((node) => {
    node.classList.remove("running", "complete", "related", "skipped");
    if (!keepSelection) node.classList.remove("selected");
  });
  elements.graphEdges.forEach((edge) => {
    edge.classList.remove("running", "complete");
    if (!keepSelection) edge.classList.remove("selected");
  });
}

function selectGraphNode(nodeId, { reveal = false } = {}) {
  const selectedNode = elements.graphNodes.find((node) => node.dataset.node === nodeId);
  if (!selectedNode) return;

  elements.graphNodes.forEach((node) => node.classList.remove("selected", "related"));
  elements.graphEdges.forEach((edge) => edge.classList.remove("selected"));
  selectedNode.classList.add("selected");

  const relatedIds = new Set();
  elements.graphEdges.forEach((edge) => {
    const isConnected = edge.dataset.from === nodeId || edge.dataset.to === nodeId;
    if (!isConnected) return;
    edge.classList.add("selected");
    relatedIds.add(edge.dataset.from);
    relatedIds.add(edge.dataset.to);
  });
  relatedIds.delete(nodeId);
  elements.graphNodes.forEach((node) => {
    node.classList.toggle("related", relatedIds.has(node.dataset.node));
  });

  const label = selectedNode.querySelector("strong")?.textContent || nodeId;
  elements.graphStatus.textContent = `${label} · ${selectedNode.dataset.tech}`;

  if (reveal) {
    const nodeCenterX = (selectedNode.offsetLeft + selectedNode.offsetWidth / 2) * graphScale;
    const nodeCenterY = (selectedNode.offsetTop + selectedNode.offsetHeight / 2) * graphScale;
    elements.graphViewport.scrollTo({
      left: nodeCenterX - elements.graphViewport.clientWidth / 2,
      top: nodeCenterY - elements.graphViewport.clientHeight / 2,
      behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
    });
    selectedNode.focus({ preventScroll: true });
  }
}

const graphRunSteps = [
  { nodes: ["pdf", "docx", "image"], edges: [], status: "Files enter the graph" },
  {
    nodes: ["parser", "vision"],
    edges: ["edge-pdf-parser", "edge-docx-parser", "edge-image-vision"],
    status: "Text and visual content are extracted in parallel",
  },
  {
    nodes: ["chunk"],
    edges: ["edge-parser-chunk", "edge-vision-chunk"],
    status: "Evidence is merged into source-aware chunks",
  },
  { nodes: ["embed"], edges: ["edge-chunk-embed"], status: "Chunks become multilingual vectors" },
  { nodes: ["faiss"], edges: ["edge-embed-faiss"], status: "FAISS persists the searchable index" },
  { nodes: ["question"], edges: [], status: "A question starts the answer graph" },
  { nodes: ["qembed"], edges: ["edge-question-qembed"], status: "The question becomes a query vector" },
  {
    nodes: ["retrieve"],
    edges: ["edge-qembed-retrieve", "edge-faiss-retrieve"],
    status: "FAISS returns the closest multimodal evidence",
  },
  { nodes: ["context"], edges: ["edge-retrieve-context"], status: "Retrieved evidence becomes grounded context" },
  { nodes: ["router"], edges: ["edge-context-router"], status: "The provider adapter selects an inference route" },
];

async function runArchitectureGraph() {
  const token = ++graphRunToken;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const provider = elements.provider.value === "gemini" ? "gemini" : "ollama";
  const providerNode = provider === "gemini" ? "gemini" : "qwen";
  const otherProviderNode = provider === "gemini" ? "qwen" : "gemini";
  const providerEdge = provider === "gemini" ? "edge-router-gemini" : "edge-router-qwen";
  const answerEdge = provider === "gemini" ? "edge-gemini-answer" : "edge-qwen-answer";
  const steps = [
    ...graphRunSteps,
    {
      nodes: [providerNode],
      edges: [providerEdge],
      status: provider === "gemini" ? "Gemini generates from retrieved evidence" : "Qwen3-VL runs locally through Ollama",
    },
    { nodes: ["answer"], edges: [answerEdge], status: "The response is assembled with inline citations" },
    { nodes: ["end"], edges: ["edge-answer-end"], status: "Grounded answer returned" },
  ];

  clearGraphHighlights();
  elements.graphNodes.find((node) => node.dataset.node === otherProviderNode)?.classList.add("skipped");
  elements.graphRun.disabled = true;
  elements.graphRun.setAttribute("aria-label", "Architecture flow running");

  for (const step of steps) {
    if (token !== graphRunToken) return;
    const stepNodes = step.nodes.map((id) => elements.graphNodes.find((node) => node.dataset.node === id)).filter(Boolean);
    const stepEdges = step.edges.map((id) => document.getElementById(id)).filter(Boolean);
    stepNodes.forEach((node) => node.classList.add("running"));
    stepEdges.forEach((edge) => edge.classList.add("running"));
    elements.graphStatus.textContent = step.status;

    await wait(reducedMotion ? 80 : 300);
    if (token !== graphRunToken) return;
    stepNodes.forEach((node) => {
      node.classList.remove("running");
      node.classList.add("complete");
    });
    stepEdges.forEach((edge) => {
      edge.classList.remove("running");
      edge.classList.add("complete");
    });
  }

  elements.graphStatus.textContent = `Complete · ${provider === "gemini" ? "Gemini API" : "Qwen3-VL local"} · cited answer`;
  elements.graphRun.disabled = false;
  elements.graphRun.setAttribute("aria-label", "Replay architecture flow");
}

function switchView(view, { focusTab = false } = {}) {
  const architectureActive = view === "architecture";
  state.activeView = architectureActive ? "architecture" : "chat";

  elements.chatView.hidden = architectureActive;
  elements.architectureView.hidden = !architectureActive;
  elements.chatComposer.hidden = architectureActive;
  elements.sidebar.classList.toggle("architecture-hidden", architectureActive);
  elements.mainPanel.classList.toggle("architecture-mode", architectureActive);
  closeMobileSidebar();

  elements.viewTabs.forEach((tab) => {
    const selected = tab.dataset.view === state.activeView;
    tab.classList.toggle("active", selected);
    tab.setAttribute("aria-selected", String(selected));
    tab.tabIndex = selected ? 0 : -1;
    if (selected && focusTab) tab.focus();
  });

  if (architectureActive) {
    elements.appState.classList.add("ready");
    elements.appStateLabel.textContent = "Interactive graph";
    if (!graphHasFitted) {
      graphAutoFit = true;
      window.requestAnimationFrame(fitGraph);
      window.setTimeout(() => {
        if (state.activeView === "architecture") fitGraph();
      }, 450);
    }
  } else {
    restoreChatTopbarState();
  }

  window.scrollTo({
    top: 0,
    behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches
      ? "auto"
      : "smooth",
  });
}

elements.provider.addEventListener("change", setProvider);
elements.sampleButton.addEventListener("click", () => loadSamples());
elements.processButton.addEventListener("click", processDocuments);
elements.heroProcessButton.addEventListener("click", processDocuments);
elements.heroArchitectureButton.addEventListener("click", () => switchView("architecture"));

const sceneRotation = {
  x: -8,
  y: 12,
  drag: null,
};

function clampSceneRotation(value) {
  return Math.min(38, Math.max(-38, value));
}

function renderSceneRotation() {
  elements.sceneTilt.style.setProperty("--scene-x", `${sceneRotation.x.toFixed(2)}deg`);
  elements.sceneTilt.style.setProperty("--scene-y", `${sceneRotation.y.toFixed(2)}deg`);
}

elements.knowledgeScene.addEventListener("pointerdown", (event) => {
  if (event.button !== 0) return;
  sceneRotation.drag = {
    pointerId: event.pointerId,
    startX: event.clientX,
    startY: event.clientY,
    rotationX: sceneRotation.x,
    rotationY: sceneRotation.y,
  };
  elements.knowledgeScene.setPointerCapture(event.pointerId);
  elements.knowledgeScene.classList.add("dragging");
});

elements.knowledgeScene.addEventListener("pointermove", (event) => {
  if (sceneRotation.drag && event.pointerId === sceneRotation.drag.pointerId) {
    const deltaX = event.clientX - sceneRotation.drag.startX;
    const deltaY = event.clientY - sceneRotation.drag.startY;
    sceneRotation.x = clampSceneRotation(sceneRotation.drag.rotationX - deltaY * 0.24);
    sceneRotation.y = clampSceneRotation(sceneRotation.drag.rotationY + deltaX * 0.28);
    renderSceneRotation();
    return;
  }

  if (event.pointerType !== "mouse" || event.buttons) return;
  const bounds = elements.knowledgeScene.getBoundingClientRect();
  const horizontal = (event.clientX - bounds.left) / bounds.width - 0.5;
  const vertical = (event.clientY - bounds.top) / bounds.height - 0.5;
  sceneRotation.x = -8 - vertical * 8;
  sceneRotation.y = 12 + horizontal * 12;
  renderSceneRotation();
});

function finishSceneDrag(event) {
  if (!sceneRotation.drag || event.pointerId !== sceneRotation.drag.pointerId) return;
  sceneRotation.drag = null;
  elements.knowledgeScene.classList.remove("dragging");
}

elements.knowledgeScene.addEventListener("pointerup", finishSceneDrag);
elements.knowledgeScene.addEventListener("pointercancel", finishSceneDrag);
elements.knowledgeScene.addEventListener("pointerleave", () => {
  if (sceneRotation.drag) return;
  sceneRotation.x = -8;
  sceneRotation.y = 12;
  renderSceneRotation();
});

elements.knowledgeScene.addEventListener("keydown", (event) => {
  const keyDelta = 4;
  if (!["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Home"].includes(event.key)) return;
  event.preventDefault();
  if (event.key === "Home") {
    sceneRotation.x = -8;
    sceneRotation.y = 12;
  }
  if (event.key === "ArrowUp") sceneRotation.x = clampSceneRotation(sceneRotation.x + keyDelta);
  if (event.key === "ArrowDown") sceneRotation.x = clampSceneRotation(sceneRotation.x - keyDelta);
  if (event.key === "ArrowLeft") sceneRotation.y = clampSceneRotation(sceneRotation.y - keyDelta);
  if (event.key === "ArrowRight") sceneRotation.y = clampSceneRotation(sceneRotation.y + keyDelta);
  renderSceneRotation();
});

elements.clearButton.addEventListener("click", () => {
  resetIndexState();
  renderFiles();
  showToast("Demo reset. Reload the synthetic sample set when you are ready.");
});

elements.fileInput.addEventListener("change", (event) => {
  handleFiles(event.target.files);
  event.target.value = "";
});

["dragenter", "dragover"].forEach((eventName) => {
  elements.uploadZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    elements.uploadZone.classList.add("dragover");
  });
});

["dragleave", "drop"].forEach((eventName) => {
  elements.uploadZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    elements.uploadZone.classList.remove("dragover");
  });
});

elements.uploadZone.addEventListener("drop", (event) => {
  handleFiles(event.dataTransfer.files);
});

elements.chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  askQuestion(elements.questionInput.value);
});

elements.mobileMenu.addEventListener("click", () => {
  const isOpen = elements.sidebar.classList.toggle("open");
  elements.mobileMenu.setAttribute("aria-expanded", String(isOpen));
});

elements.viewTabs.forEach((tab) => {
  tab.addEventListener("click", () => switchView(tab.dataset.view));
  tab.addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    event.preventDefault();
    const currentIndex = elements.viewTabs.indexOf(tab);
    let nextIndex = currentIndex;
    if (event.key === "ArrowRight") nextIndex = (currentIndex + 1) % elements.viewTabs.length;
    if (event.key === "ArrowLeft") nextIndex = (currentIndex - 1 + elements.viewTabs.length) % elements.viewTabs.length;
    if (event.key === "Home") nextIndex = 0;
    if (event.key === "End") nextIndex = elements.viewTabs.length - 1;
    switchView(elements.viewTabs[nextIndex].dataset.view, { focusTab: true });
  });
});

elements.graphNodes.forEach((node) => {
  node.addEventListener("click", () => {
    if (node.dataset.node === "qwen" || node.dataset.node === "gemini") {
      elements.provider.value = node.dataset.node === "gemini" ? "gemini" : "ollama";
      setProvider();
    }
    selectGraphNode(node.dataset.node);
  });
});

elements.graphTechButtons.forEach((button) => {
  button.addEventListener("click", () => selectGraphNode(button.dataset.focusNode, { reveal: true }));
});

elements.graphRun.addEventListener("click", runArchitectureGraph);
elements.graphFit.addEventListener("click", () => {
  graphAutoFit = true;
  fitGraph();
});
elements.graphZoomIn.addEventListener("click", () => {
  graphAutoFit = false;
  updateGraphScale(graphScale + 0.1);
});
elements.graphZoomOut.addEventListener("click", () => {
  graphAutoFit = false;
  updateGraphScale(graphScale - 0.1);
});

if ("ResizeObserver" in window) {
  const graphResizeObserver = new ResizeObserver(() => {
    if (state.activeView !== "architecture" || !graphAutoFit) return;
    window.requestAnimationFrame(fitGraph);
  });
  graphResizeObserver.observe(elements.graphViewport);
}

let graphPan = null;
elements.graphViewport.addEventListener("pointerdown", (event) => {
  if (event.pointerType !== "mouse" || event.target.closest("button")) return;
  graphPan = {
    pointerId: event.pointerId,
    x: event.clientX,
    y: event.clientY,
    left: elements.graphViewport.scrollLeft,
    top: elements.graphViewport.scrollTop,
  };
  elements.graphViewport.setPointerCapture(event.pointerId);
  elements.graphViewport.classList.add("dragging");
});

elements.graphViewport.addEventListener("pointermove", (event) => {
  if (!graphPan || event.pointerId !== graphPan.pointerId) return;
  elements.graphViewport.scrollLeft = graphPan.left - (event.clientX - graphPan.x);
  elements.graphViewport.scrollTop = graphPan.top - (event.clientY - graphPan.y);
});

function endGraphPan(event) {
  if (!graphPan || event.pointerId !== graphPan.pointerId) return;
  graphPan = null;
  elements.graphViewport.classList.remove("dragging");
}

elements.graphViewport.addEventListener("pointerup", endGraphPan);
elements.graphViewport.addEventListener("pointercancel", endGraphPan);
elements.graphViewport.addEventListener("wheel", (event) => {
  if (!event.ctrlKey && !event.metaKey) return;
  event.preventDefault();
  graphAutoFit = false;
  updateGraphScale(graphScale + (event.deltaY < 0 ? 0.08 : -0.08));
}, { passive: false });

document.addEventListener("click", (event) => {
  if (
    window.innerWidth <= 820 &&
    elements.sidebar.classList.contains("open") &&
    !elements.sidebar.contains(event.target) &&
    !elements.mobileMenu.contains(event.target)
  ) {
    closeMobileSidebar();
  }
});

elements.closeDialog.addEventListener("click", () => elements.sourceDialog.close());
elements.sourceDialog.addEventListener("click", (event) => {
  if (event.target === elements.sourceDialog) elements.sourceDialog.close();
});

elements.aboutDemoButton.addEventListener("click", () => elements.aboutDialog.showModal());
elements.closeAboutDialog.addEventListener("click", () => elements.aboutDialog.close());
elements.aboutDialog.addEventListener("click", (event) => {
  if (event.target === elements.aboutDialog) elements.aboutDialog.close();
});

elements.graphShell.dataset.provider = elements.provider.value;
renderFiles();
