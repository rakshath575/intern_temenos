let analysis = null;
let selectedIndex = 0;
let activeCategory = "All";
let graphFocus = { type: "root" };
let selectedJsonFiles = [];
let selectedZipFile = null;

const $ = (id) => document.getElementById(id);

async function loadAnalysis() {
  setLoading();
  const response = await fetch("/api/analysis");
  if (!response.ok) {
    throw new Error(`Analysis failed: ${response.status}`);
  }
  analysis = await response.json();
  $("sourceStatus").textContent = "Source: sample workspace";
  $("archiveSummary").hidden = true;
  selectedIndex = 0;
  activeCategory = "All";
  graphFocus = { type: "root" };
  render();
}

async function analyzeSelectedZip() {
  if (!selectedZipFile) {
    $("sourceStatus").textContent = "Choose a ZIP file first.";
    return;
  }
  if (!selectedZipFile.name.toLowerCase().endsWith(".zip")) {
    throw new Error("The selected file must be a .zip archive.");
  }

  setUploadBusy(true);
  $("sourceStatus").textContent = `Uploading and analyzing ${selectedZipFile.name}...`;
  try {
    const response = await fetch("/api/analyze-zip", {
      method: "POST",
      headers: {
        "Content-Type": "application/zip",
        "X-Archive-Name": selectedZipFile.name,
      },
      body: selectedZipFile,
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || "ZIP analysis failed.");
    }
    applyUploadedAnalysis(payload);
    const archive = payload.archive || {};
    $("sourceStatus").textContent = `Source: ${selectedZipFile.name} (${payload.products.length} product(s), ${archive.validJsonFiles || 0} valid JSON record(s))`;
    renderArchiveSummary(archive);
  } finally {
    setUploadBusy(false);
  }
}

function applyUploadedAnalysis(payload) {
  if (!payload.products?.length) {
    throw new Error("No recognizable T24 AA product catalog was found.");
  }
  analysis = payload;
  selectedIndex = 0;
  activeCategory = "All";
  graphFocus = { type: "product", productIndex: 0 };
  render();
}

function renderArchiveSummary(archive) {
  const summary = $("archiveSummary");
  summary.hidden = false;
  summary.innerHTML = `
    <strong>Archive analysis complete</strong>
    <span>${escapeHtml(archive.entryCount || 0)} entries inspected</span>
    <span>${escapeHtml(archive.validJsonFiles || 0)} valid JSON records</span>
    <span>${escapeHtml(archive.skippedFiles || 0)} skipped</span>
  `;
}

function setUploadBusy(isBusy) {
  $("analyzeZipBtn").disabled = isBusy;
  $("analyzeZipBtn").textContent = isBusy ? "Analyzing..." : "Analyze ZIP";
}

async function analyzeSelectedFiles() {
  if (!selectedJsonFiles.length) {
    $("sourceStatus").textContent = "Choose a JSON folder or JSON files first.";
    return;
  }
  $("sourceStatus").textContent = `Reading ${selectedJsonFiles.length} selected file(s)...`;
  const files = [];
  for (const file of selectedJsonFiles) {
    try {
      const text = await file.text();
      const data = JSON.parse(text);
      files.push({
        path: file.webkitRelativePath || file.name,
        name: file.name,
        data,
      });
    } catch {
      // Ignore non-JSON or invalid files in selected folders.
    }
  }
  if (!files.length) {
    $("sourceStatus").textContent = "No valid JSON files were found in the selection.";
    return;
  }

  $("sourceStatus").textContent = `Analyzing ${files.length} valid JSON file(s)...`;
  const response = await fetch("/api/analyze-json", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ files }),
  });
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || "Uploaded JSON analysis failed.");
  }
  if (!payload.products?.length) {
    throw new Error("The selected JSON files did not contain a recognizable AA product catalog.");
  }
  applyUploadedAnalysis(payload);
  $("sourceStatus").textContent = `Source: uploaded JSON (${files.length} file(s), ${analysis.products.length} product(s))`;
  $("archiveSummary").hidden = true;
}

function setLoading() {
  $("plainSummary").textContent = "Preparing a simple explanation...";
}

function render() {
  renderSummary();
  renderTabs();
  renderProductGraph();
  renderProduct();
  renderComparison();
}

function renderSummary() {
  $("plainSummary").textContent = analysis.summary.plain;
  const metrics = [
    ["Products", analysis.summary.totalProducts],
    ["Business rules", analysis.summary.totalFeatures],
    ["Automatic work", analysis.summary.totalCalculations],
    ["Currencies", uniqueCurrencies().length],
  ];
  $("metrics").innerHTML = metrics.map(([label, value]) => `
    <div class="metric">
      <strong>${escapeHtml(value)}</strong>
      <span>${escapeHtml(label)}</span>
    </div>
  `).join("");
}

function renderTabs() {
  $("productTabs").innerHTML = analysis.products.map((product, index) => `
    <button class="tab ${index === selectedIndex ? "active" : ""}" type="button" data-index="${index}">
      <strong>${escapeHtml(product.simpleName)}</strong>
      <span>${escapeHtml(product.simpleName)} product</span>
    </button>
  `).join("");

  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      selectedIndex = Number(tab.dataset.index);
      activeCategory = "All";
      graphFocus = { type: "product", productIndex: selectedIndex };
      renderProductGraph();
      renderProduct();
      renderTabs();
    });
  });
}

function renderProductGraph() {
  if (!analysis) {
    return;
  }

  const product = getGraphProduct();
  const related = graphFocus.type === "feature" ? relatedFeatures(product, graphFocus.featureCode) : [];
  const relatedCodes = new Set(related.map((item) => item.code));
  const activeCode = graphFocus.type === "feature" ? graphFocus.featureCode : "";
  const categories = [...new Set(product.featureCards.map((card) => card.category))];
  const activeCard = activeCode ? product.featureCards.find((card) => card.code === activeCode) : null;

  $("graphCanvas").innerHTML = `
    <div class="product-tree-board">
      <div class="tree-root-row">
        <button class="tree-product-node ${graphFocus.type === "product" ? "active" : ""}" type="button" data-product-focus="true">
          <strong>${escapeHtml(product.simpleName)}</strong>
          <span>${escapeHtml(product.propertyCount)} properties, ${escapeHtml(getFeatureRelationships(product).length)} relationships</span>
        </button>
        <p>Click a feature node. Related nodes turn amber, and the inspector explains exactly what the connection means.</p>
      </div>
      ${activeCard ? relationshipFlowMarkup(activeCard, related) : mapPrimerMarkup(product)}
      <div class="tree-branch-line" aria-hidden="true"></div>
      <div class="tree-columns">
        ${categories.map((category) => {
          const cards = product.featureCards.filter((card) => card.category === category);
          return `
            <section class="tree-column ${graphFocus.type === "category" && graphFocus.category === category ? "active" : ""}">
              <button class="tree-category-node" type="button" data-category="${escapeHtml(category)}">
                <strong>${escapeHtml(category)}</strong>
                <span>${escapeHtml(cards.length)} properties</span>
              </button>
              <div class="tree-property-list">
                ${cards.map((card) => `
                  <button
                    type="button"
                    class="tree-property-node ${card.code === activeCode ? "active" : ""} ${relatedCodes.has(card.code) ? "related" : ""}"
                    data-feature-code="${escapeHtml(card.code)}"
                    data-feature-category="${escapeHtml(card.category)}"
                  >
                    <span>${escapeHtml(card.title)}</span>
                    <small>${escapeHtml(card.code)}</small>
                  </button>
                `).join("")}
              </div>
            </section>
          `;
        }).join("")}
      </div>
    </div>
  `;

  document.querySelector("[data-product-focus]")?.addEventListener("click", () => {
    graphFocus = { type: "product", productIndex: selectedIndex };
    renderProductGraph();
  });
  document.querySelectorAll(".tree-category-node").forEach((button) => {
    button.addEventListener("click", () => {
      graphFocus = { type: "category", productIndex: selectedIndex, category: button.dataset.category };
      renderProductGraph();
    });
  });
  document.querySelectorAll(".tree-property-node").forEach((button) => {
    button.addEventListener("click", () => {
      graphFocus = {
        type: "feature",
        productIndex: selectedIndex,
        category: button.dataset.featureCategory,
        featureCode: button.dataset.featureCode,
      };
      renderProductGraph();
    });
  });
  document.querySelectorAll(".flow-link").forEach((button) => {
    button.addEventListener("click", () => {
      const next = product.featureCards.find((item) => item.code === button.dataset.flowCode);
      if (!next) {
        return;
      }
      graphFocus = { type: "feature", productIndex: selectedIndex, category: next.category, featureCode: next.code };
      renderProductGraph();
    });
  });

  renderGraphDetails();
}

function mapPrimerMarkup(product) {
  const groups = relationshipSummary(product);
  return `
    <div class="map-primer">
      <div>
        <strong>How to read this map</strong>
        <p>Top node is the product. It splits into business classes. Each class contains feature nodes. Click a feature to see related nodes and the reason for each connection.</p>
      </div>
      <div class="map-primer-grid">
        ${groups.slice(0, 5).map((item) => `<span>${escapeHtml(item)}</span>`).join("")}
      </div>
    </div>
  `;
}

function relationshipFlowMarkup(activeCard, related) {
  return `
    <div class="relationship-flow">
      <div class="flow-node selected">
        <span>Selected node</span>
        <strong>${escapeHtml(activeCard.title)}</strong>
        <small>${escapeHtml(activeCard.category)}</small>
      </div>
      <div class="flow-links">
        ${related.length ? related.slice(0, 6).map((item) => `
          <button type="button" class="flow-link" data-flow-code="${escapeHtml(item.code)}">
            <span>${escapeHtml(item.direction)}</span>
            <strong>${escapeHtml(item.title)}</strong>
            <small>${escapeHtml(item.reason)}</small>
          </button>
        `).join("") : `<p>No direct related nodes found. Use the inspector for this node's internal rules.</p>`}
      </div>
    </div>
  `;
}

function buildGraph() {
  const width = 1720;
  const selectedProduct = getGraphProduct();
  const productCount = analysis.products.length;
  const nodes = [{
    id: "root",
    label: "T24 Account Products",
    meta: `${analysis.products.length} products`,
    kind: "root",
    x: 24,
    y: Math.max(80, productCount * 46),
    focus: { type: "root" },
  }];
  const edges = [];

  analysis.products.forEach((product, index) => {
    const y = 64 + index * 120;
    nodes.push({
      id: `product:${index}`,
      label: product.simpleName,
      meta: `${product.propertyCount} properties`,
      kind: "product",
      x: 250,
      y,
      focus: { type: "product", productIndex: index },
    });
    edges.push({ from: "root", to: `product:${index}`, kind: "structure" });
  });

  if (graphFocus.type !== "root") {
    const categories = [...new Set(selectedProduct.featureCards.map((card) => card.category))];
    categories.forEach((category, index) => {
      const categoryY = 28 + index * 270;
      const cards = selectedProduct.featureCards.filter((card) => card.category === category);

      nodes.push({
        id: `category:${selectedIndex}:${category}`,
        label: category,
        meta: `${cards.length} properties`,
        kind: "category",
        x: 470,
        y: categoryY,
        focus: { type: "category", productIndex: selectedIndex, category },
      });
      edges.push({ from: `product:${selectedIndex}`, to: `category:${selectedIndex}:${category}`, kind: "structure" });

      cards.forEach((card, cardIndex) => {
        const column = cardIndex % 3;
        const row = Math.floor(cardIndex / 3);
        nodes.push({
          id: `feature:${selectedIndex}:${card.code}`,
          label: card.title,
          meta: card.code,
          kind: "feature",
          x: 720 + column * 220,
          y: categoryY + row * 72,
          focus: { type: "feature", productIndex: selectedIndex, category, featureCode: card.code },
        });
        edges.push({ from: `category:${selectedIndex}:${category}`, to: `feature:${selectedIndex}:${card.code}`, kind: "structure" });
      });
    });

    getFeatureRelationships(selectedProduct).forEach((relation) => {
      edges.push({
        from: `feature:${selectedIndex}:${relation.from}`,
        to: `feature:${selectedIndex}:${relation.to}`,
        kind: "relationship",
        label: relation.label,
      });
    });
  }

  if (graphFocus.type === "feature") {
    const card = selectedProduct.featureCards.find((item) => item.code === graphFocus.featureCode);
    if (card) {
      card.deepDetails.slice(0, 8).forEach((detail, index) => {
        nodes.push({
          id: `detail:${selectedIndex}:${card.code}:${index}`,
          label: detail.label,
          meta: shortText(detail.value, 46),
          kind: "detail",
          x: 1420,
          y: 30 + index * 86,
          focus: { type: "feature", productIndex: selectedIndex, category: card.category, featureCode: card.code },
        });
        edges.push({
          from: `feature:${selectedIndex}:${card.code}`,
          to: `detail:${selectedIndex}:${card.code}:${index}`,
          kind: "structure",
        });
      });
    }
  }

  const height = Math.max(620, ...nodes.map((node) => node.y + 100));
  const nodeMap = new Map(nodes.map((node) => [node.id, node]));
  const activeId = graphActiveId();
  const relatedIds = relatedNodeIds(edges, activeId);
  return { width, height, nodes, edges, nodeMap, activeId, relatedIds };
}

function renderGraphDetails() {
  const product = getGraphProduct();

  if (graphFocus.type === "root") {
    $("graphDetails").innerHTML = `
      <h3>Map guide</h3>
      <p>Select a product from the left, then click any feature node to see only the relationships that matter for that feature.</p>
      <dl class="graph-facts">
        <dt>Products</dt><dd>${escapeHtml(analysis.products.map((item) => item.simpleName).join(", "))}</dd>
        <dt>Path</dt><dd>Product -> Feature class -> Feature node -> Setup explanation</dd>
      </dl>
    `;
    return;
  }

  if (graphFocus.type === "product") {
    const relationshipCount = getFeatureRelationships(product).length;
    const relationshipGroups = relationshipSummary(product);
    $("graphDetails").innerHTML = `
      <h3>${escapeHtml(product.simpleName)}</h3>
      <p>${escapeHtml(product.plainSummary)}</p>
      <dl class="graph-facts">
        <dt>Currencies</dt><dd>${escapeHtml(product.currencies.join(", ") || "Not listed")}</dd>
        <dt>Properties</dt><dd>${escapeHtml(product.propertyCount)}</dd>
        <dt>Automatic work</dt><dd>${escapeHtml(product.calculationCount)}</dd>
        <dt>Relationships</dt><dd>${escapeHtml(relationshipCount)} visible links between properties</dd>
      </dl>
      <h4>Relationship groups</h4>
      <ul class="graph-list">${relationshipGroups.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
    `;
    return;
  }

  if (graphFocus.type === "category") {
    const cards = product.featureCards.filter((card) => card.category === graphFocus.category);
    const related = categoryRelationships(product, graphFocus.category);
    $("graphDetails").innerHTML = `
      <h3>${escapeHtml(graphFocus.category)}</h3>
      <p>This class groups related product behavior for ${escapeHtml(product.simpleName)}.</p>
      <dl class="graph-facts">
        <dt>Product</dt><dd>${escapeHtml(product.simpleName)}</dd>
        <dt>Properties inside</dt><dd>${escapeHtml(cards.length)}</dd>
        <dt>Linked outside</dt><dd>${escapeHtml(related.length)} relationship(s)</dd>
      </dl>
      <ul class="graph-list">${cards.slice(0, 10).map((card) => `<li>${escapeHtml(card.title)}</li>`).join("")}</ul>
      ${related.length ? `<h4>Relationships to other classes</h4><ul class="graph-list">${related.slice(0, 8).map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>` : ""}
    `;
    return;
  }

  const card = product.featureCards.find((item) => item.code === graphFocus.featureCode);
  if (!card) {
    return;
  }

  const related = relatedFeatures(product, card.code);
  const classLinks = relatedClassSummary(card, related);
  $("graphDetails").innerHTML = `
    <p class="eyebrow">Relationship Inspector</p>
    <h3>${escapeHtml(card.title)}</h3>
    <p>${escapeHtml(card.meaning)}</p>
    <dl class="graph-facts">
      <dt>Product</dt><dd>${escapeHtml(product.simpleName)}</dd>
      <dt>Class</dt><dd>${escapeHtml(card.category)}</dd>
      <dt>Path</dt><dd>${escapeHtml(product.simpleName)} -> ${escapeHtml(card.category)} -> ${escapeHtml(card.title)}</dd>
      <dt>Related nodes</dt><dd>${escapeHtml(related.length)}</dd>
    </dl>
    <h4>What this node means</h4>
    <div class="inspector-callout">
      <strong>${escapeHtml(card.customerImpact)}</strong>
      <p>${escapeHtml(card.condition)}</p>
    </div>
    ${related.length ? `
      <h4>Related classes</h4>
      <ul class="graph-list">${classLinks.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
      <h4>How each node is related</h4>
      <div class="relationship-table" role="table" aria-label="Property relationships">
        <div class="relationship-row heading" role="row">
          <span>Node</span>
          <span>Related class</span>
          <span>Meaning</span>
        </div>
        ${related.map((item) => `
          <button type="button" class="relationship-row" data-related-code="${escapeHtml(item.code)}" role="row">
            <span>${escapeHtml(item.title)}</span>
            <span>${escapeHtml(item.category)}</span>
            <span>${escapeHtml(item.direction)}: ${escapeHtml(item.reason)}</span>
          </button>
        `).join("")}
      </div>
      <h4>Quick jump</h4>
      <div class="relationship-list">
        ${related.map((item) => `
          <button type="button" class="relationship-chip" data-related-code="${escapeHtml(item.code)}">
            ${escapeHtml(item.title)}
            <small>${escapeHtml(item.category)}</small>
          </button>
        `).join("")}
      </div>
    ` : `
      <div class="inspector-callout">
        <strong>No direct relationship rule is defined for this node yet.</strong>
        <p>It still belongs to the ${escapeHtml(card.category)} class and has detailed setup below.</p>
      </div>
    `}
    <h4>Inside this node</h4>
    <div class="graph-detail-list">
      ${card.deepDetails.slice(0, 6).map((detail) => `
        <div>
          <strong>${escapeHtml(detail.label)}</strong>
          <p>${escapeHtml(detail.value)}</p>
        </div>
      `).join("")}
    </div>
  `;

  document.querySelectorAll(".relationship-chip, .relationship-row:not(.heading)").forEach((button) => {
    button.addEventListener("click", () => {
      const next = product.featureCards.find((item) => item.code === button.dataset.relatedCode);
      if (!next) {
        return;
      }
      graphFocus = { type: "feature", productIndex: selectedIndex, category: next.category, featureCode: next.code };
      renderProductGraph();
    });
  });
}

function edgePath(from, to, kind = "structure") {
  const x1 = from.x + 176;
  const y1 = from.y + 36;
  const x2 = to.x;
  const y2 = to.y + 36;
  const mid = x1 + Math.max(40, (x2 - x1) / 2);
  if (kind === "relationship") {
    const lift = y1 === y2 ? 70 : 0;
    return `M ${x1} ${y1} C ${mid} ${y1 - lift}, ${mid} ${y2 - lift}, ${x2} ${y2}`;
  }
  return `M ${x1} ${y1} C ${mid} ${y1}, ${mid} ${y2}, ${x2} ${y2}`;
}

function relatedNodeIds(edges, activeId) {
  const ids = new Set();
  edges.forEach((edge) => {
    if (edge.kind !== "relationship") {
      return;
    }
    if (edge.from === activeId) {
      ids.add(edge.to);
    }
    if (edge.to === activeId) {
      ids.add(edge.from);
    }
  });
  return ids;
}

function getFeatureRelationships(product) {
  const available = new Set(product.featureCards.map((card) => card.code));
  const rules = [
    ["TAX", "CRINTEREST", "tax is applied to credit interest"],
    ["STATEMENT", "CRINTEREST", "statements show credit interest"],
    ["STATEMENT", "DRINTEREST", "statements show debit interest"],
    ["STATEMENT", "MGMTFEE", "statements can show management fees"],
    ["ACTIVITY.CHARGES", "DORMANCY", "dormancy events can trigger charges"],
    ["ACTIVITY.CHARGES", "LIMITFEES", "limit events can trigger fees"],
    ["ACTIVITY.CHARGES", "PAYFEES", "payment events can trigger fees"],
    ["ACTIVITY.CHARGES", "RETURNFEES", "returned-item events can trigger fees"],
    ["ACTIVITY.CHARGES", "NSFREVERSALFEES", "insufficient-funds reversal can trigger fees"],
    ["ACTIVITY.CHARGES", "DORCLOSEADVFEE", "dormancy closure advice can trigger fees"],
    ["ACTIVITY.CHARGES", "CLOSUREFEE", "payoff or closure can trigger fees"],
    ["ACTIVITY.CHARGES", "TXNFEE", "transactions can trigger fees"],
    ["BALANCE.AVAILABILITY", "LIMIT", "available balance checks the limit setup"],
    ["BALANCE.AVAILABILITY", "DRINTEREST", "overdrawn balance can affect debit interest"],
    ["BALANCE.MAINTENANCE", "BALANCE.AVAILABILITY", "maintained balances feed available balance"],
    ["LIMIT", "FACILITY", "facilities can depend on limit behavior"],
    ["LIMIT", "DRINTEREST", "using a limit can create debit interest"],
    ["LIMIT", "LIMITFEES", "using a limit can create fees"],
    ["FACILITY", "CARDISSUEFEE", "card facility can create card issue fee"],
    ["FACILITY", "CHEQUEWD", "cheque facility links to cheque withdrawals"],
    ["DORMANCY", "DORMANCYFEE", "inactive accounts can create dormancy fees"],
    ["DORMANCY", "CLOSURE", "dormancy can lead toward closure"],
    ["CLOSURE", "PAYOFF", "closure uses settlement/payoff behavior"],
    ["CLOSURE", "CLOSUREFEE", "closure can create a closure fee"],
    ["CLOSURE", "DORCLOSEADVFEE", "dormancy closure advice can be charged"],
    ["SCHEDULE", "CRINTEREST", "scheduled processing can run credit interest"],
    ["SCHEDULE", "DRINTEREST", "scheduled processing can run debit interest"],
    ["SCHEDULE", "MGMTFEE", "scheduled processing can run management fees"],
    ["SCHEDULE", "PERIODICCHARGES", "scheduled processing can run recurring charges"],
    ["PREFPRICING", "CRINTEREST", "preferential pricing can affect credit interest"],
    ["PREFPRICING", "DRINTEREST", "preferential pricing can affect debit interest"],
    ["PREFPRICING", "MGMTFEE", "preferential pricing can affect fees"],
    ["ACCOUNTING", "CRINTEREST", "accounting posts credit interest"],
    ["ACCOUNTING", "DRINTEREST", "accounting posts debit interest"],
    ["ACCOUNTING", "MGMTFEE", "accounting posts fees"],
    ["ACCOUNTING", "TAX", "accounting posts tax"],
    ["ACCOUNTING", "ACTIVITY.CHARGES", "accounting posts event charges"],
    ["CUSTOMER", "ELIGIBILITY", "customer data is used for eligibility"],
    ["CUSTOMER", "OFFICERS", "customer relationship links to officers"],
  ];

  return rules
    .filter(([from, to]) => available.has(from) && available.has(to))
    .map(([from, to, label]) => ({ from, to, label }));
}

function relatedFeatures(product, code) {
  return getFeatureRelationships(product)
    .filter((relation) => relation.from === code || relation.to === code)
    .map((relation) => {
      const relatedCode = relation.from === code ? relation.to : relation.from;
      const card = product.featureCards.find((item) => item.code === relatedCode);
      const direction = relation.from === code ? "This property affects it" : "It affects this property";
      return {
        code: relatedCode,
        title: card ? card.title : readableFeature(relatedCode),
        category: card ? card.category : "Other product rules",
        direction,
        reason: relation.label,
      };
    });
}

function relatedClassSummary(selectedCard, related) {
  const counts = new Map();
  related.forEach((item) => {
    counts.set(item.category, (counts.get(item.category) || 0) + 1);
  });
  return [...counts.entries()].map(([category, count]) => {
    if (category === selectedCard.category) {
      return `${category}: ${count} relationship(s) inside the same class`;
    }
    return `${selectedCard.category} -> ${category}: ${count} relationship(s)`;
  });
}

function categoryRelationships(product, category) {
  const cards = product.featureCards.filter((card) => card.category === category);
  const categoryCodes = new Set(cards.map((card) => card.code));
  return getFeatureRelationships(product)
    .filter((relation) => categoryCodes.has(relation.from) !== categoryCodes.has(relation.to))
    .map((relation) => {
      const from = product.featureCards.find((card) => card.code === relation.from);
      const to = product.featureCards.find((card) => card.code === relation.to);
      return `${from ? from.title : relation.from} -> ${to ? to.title : relation.to}: ${relation.label}`;
    });
}

function relationshipSummary(product) {
  const relationships = getFeatureRelationships(product);
  const groups = {
    "Interest and tax": ["TAX", "CRINTEREST", "DRINTEREST", "PREFPRICING", "SCHEDULE"],
    "Fees and events": ["ACTIVITY.CHARGES", "DORMANCYFEE", "LIMITFEES", "PAYFEES", "RETURNFEES", "CLOSUREFEE", "TXNFEE"],
    "Balance and overdraft": ["BALANCE.AVAILABILITY", "BALANCE.MAINTENANCE", "LIMIT", "DRINTEREST"],
    "Closure lifecycle": ["DORMANCY", "CLOSURE", "PAYOFF", "DORCLOSEADVFEE"],
    "Operations": ["ACCOUNTING", "ACTIVITY.MAPPING", "CUSTOMER", "OFFICERS"],
  };

  return Object.entries(groups)
    .map(([label, codes]) => {
      const codeSet = new Set(codes);
      const count = relationships.filter((item) => codeSet.has(item.from) || codeSet.has(item.to)).length;
      return count ? `${label}: ${count} relationship(s)` : "";
    })
    .filter(Boolean);
}

function graphActiveId() {
  if (graphFocus.type === "product") {
    return `product:${selectedIndex}`;
  }
  if (graphFocus.type === "category") {
    return `category:${selectedIndex}:${graphFocus.category}`;
  }
  if (graphFocus.type === "feature") {
    return `feature:${selectedIndex}:${graphFocus.featureCode}`;
  }
  return "root";
}

function getGraphProduct() {
  const index = typeof graphFocus.productIndex === "number" ? graphFocus.productIndex : selectedIndex;
  selectedIndex = Math.max(0, Math.min(index, analysis.products.length - 1));
  return analysis.products[selectedIndex];
}

function shortText(value, maxLength) {
  const text = String(value || "");
  return text.length > maxLength ? `${text.slice(0, maxLength - 1)}...` : text;
}

function renderProduct() {
  const product = analysis.products[selectedIndex];
  $("productTitle").textContent = product.simpleName;
  $("currencyBadge").textContent = product.currencies.length ? `Works in ${product.currencies.join(", ")}` : "Currency not listed";
  $("productSummary").textContent = product.plainSummary;
  $("customerStory").textContent = product.customerStory;
  renderProductBrief(product);

  $("calculationList").innerHTML = product.calculations.length
    ? product.calculations.map((calc) => `
      <div class="explain-card">
        <strong>${escapeHtml(calc.title)}</strong>
        <p>${escapeHtml(calc.explanation)}</p>
      </div>
    `).join("")
    : `<p class="muted">No automatic calculations found.</p>`;

  renderCategoryFilters(product);
  renderFeatureCards(product);
}

function renderProductBrief(product) {
  const brief = product.productBrief;
  if (!brief) {
    $("briefHeadline").textContent = "Product brief is not available";
    $("briefSummary").textContent = "";
    $("briefSections").innerHTML = "";
    return;
  }

  $("briefHeadline").textContent = brief.headline;
  $("briefSummary").textContent = brief.aiSummary;
  $("briefSections").innerHTML = brief.sections.map((section) => `
    <section class="brief-section">
      <h4>${escapeHtml(section.title)}</h4>
      <p>${escapeHtml(section.body)}</p>
    </section>
  `).join("");
}

function renderCategoryFilters(product) {
  const categories = ["All", ...new Set(product.featureCards.map((card) => card.category))];
  if (!categories.includes(activeCategory)) {
    activeCategory = "All";
  }
  $("categoryFilters").innerHTML = categories.map((category) => `
    <button class="chip ${category === activeCategory ? "active" : ""}" type="button" data-category="${escapeHtml(category)}">
      ${escapeHtml(category)}
    </button>
  `).join("");

  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      activeCategory = chip.dataset.category;
      renderCategoryFilters(product);
      renderFeatureCards(product);
    });
  });
}

function renderFeatureCards(product) {
  const query = $("featureSearch").value.trim().toLowerCase();
  const cards = product.featureCards.filter((card) => {
    const categoryMatch = activeCategory === "All" || card.category === activeCategory;
    const textMatch = matches(card, query, ["title", "category", "meaning", "customerImpact", "condition", "currencyText"]);
    const noteMatch = !query || card.setupNotes.some((note) => note.toLowerCase().includes(query));
    return categoryMatch && (textMatch || noteMatch);
  });

  $("featureCards").innerHTML = cards.map((card, index) => `
    <article class="feature-card ${index === 0 ? "open" : ""}">
      <div class="feature-card-head">
        <div>
          <span class="feature-category">${escapeHtml(card.category)}</span>
          <h4>${escapeHtml(card.title)}</h4>
        </div>
        <div class="feature-actions">
          <button class="map-focus-btn" type="button" data-map-code="${escapeHtml(card.code)}" data-map-category="${escapeHtml(card.category)}">Show in map</button>
          <button class="small-toggle" type="button" data-card-index="${index}">${index === 0 ? "Hide details" : "Show details"}</button>
        </div>
      </div>
      <p class="feature-meaning">${escapeHtml(card.meaning)}</p>
      <div class="feature-card-body">
        <div class="feature-block">
          <strong>Why it matters</strong>
          <p>${escapeHtml(card.customerImpact)}</p>
        </div>
        <div class="feature-block">
          <strong>Condition or setup</strong>
          <p>${escapeHtml(card.condition)}</p>
        </div>
        <div class="feature-block">
          <strong>Applies to</strong>
          <p>${escapeHtml(card.currencyText)}</p>
        </div>
        <div class="feature-block">
          <strong>Extra notes</strong>
          <ul>${card.setupNotes.map((note) => `<li>${escapeHtml(note)}</li>`).join("")}</ul>
        </div>
        <div class="feature-block">
          <strong>Simple explanation from setup</strong>
          <dl class="rule-list">
            ${card.deepDetails.map((detail) => `
              <dt>${escapeHtml(detail.label)}</dt>
              <dd>${escapeHtml(detail.value)}</dd>
            `).join("")}
          </dl>
        </div>
      </div>
    </article>
  `).join("") || `<p class="muted">No feature cards match this search.</p>`;

  document.querySelectorAll(".small-toggle").forEach((button) => {
    button.addEventListener("click", () => {
      const card = button.closest(".feature-card");
      const isOpen = card.classList.toggle("open");
      button.textContent = isOpen ? "Hide details" : "Show details";
    });
  });
  document.querySelectorAll(".map-focus-btn").forEach((button) => {
    button.addEventListener("click", () => {
      graphFocus = {
        type: "feature",
        productIndex: selectedIndex,
        category: button.dataset.mapCategory,
        featureCode: button.dataset.mapCode,
      };
      renderProductGraph();
      document.querySelector(".product-map-panel")?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
}

function renderComparison() {
  const comparison = analysis.comparison;
  if (!comparison.available) {
    $("comparisonSummary").textContent = "Comparison needs at least two products.";
    $("comparisonGrid").innerHTML = "";
    return;
  }
  $("comparisonSummary").textContent = comparison.plain;
  $("comparisonGrid").innerHTML = [
    [`Extra rules in ${simpleProductName(comparison.leftProduct)}`, comparison.leftOnlyFeatures.map(readableFeature)],
    [`Extra rules in ${simpleProductName(comparison.rightProduct)}`, comparison.rightOnlyFeatures.map(readableFeature)],
    ["Common customer services", comparison.sharedFeatures.map(readableFeature).slice(0, 12)],
  ].map(([title, items]) => `
    <div class="compare-box">
      <h3>${escapeHtml(title)}</h3>
      <ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("") || "<li>None</li>"}</ul>
    </div>
  `).join("");
}

function matches(item, query, keys) {
  if (!query) {
    return true;
  }
  return keys.some((key) => String(item[key] || "").toLowerCase().includes(query));
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function uniqueCurrencies() {
  return [...new Set(analysis.products.flatMap((product) => product.currencies || []))];
}

function simpleProductName(value) {
  return String(value).replaceAll(".", " ").toLowerCase().replace(/\b\w/g, (char) => char.toUpperCase());
}

function readableFeature(code) {
  const product = analysis.products.find((item) => item.features.some((feature) => feature.code === code));
  const feature = product?.features.find((item) => item.code === code);
  return feature ? feature.title : simpleProductName(code);
}

$("refreshBtn").addEventListener("click", loadAnalysis);
$("loadSampleBtn").addEventListener("click", loadAnalysis);
$("zipFileInput").addEventListener("change", (event) => {
  selectedZipFile = event.target.files[0] || null;
  $("archiveSummary").hidden = true;
  $("sourceStatus").textContent = selectedZipFile
    ? `${selectedZipFile.name} selected. Click Analyze ZIP.`
    : "Choose a ZIP file first.";
});
$("analyzeZipBtn").addEventListener("click", () => {
  analyzeSelectedZip().catch((error) => {
    $("sourceStatus").textContent = error.message;
    setUploadBusy(false);
  });
});
$("zipDropZone").addEventListener("dragover", (event) => {
  event.preventDefault();
  event.currentTarget.classList.add("dragging");
});
$("zipDropZone").addEventListener("dragleave", (event) => {
  event.currentTarget.classList.remove("dragging");
});
$("zipDropZone").addEventListener("drop", (event) => {
  event.preventDefault();
  event.currentTarget.classList.remove("dragging");
  const file = [...event.dataTransfer.files].find((item) => item.name.toLowerCase().endsWith(".zip"));
  if (!file) {
    $("sourceStatus").textContent = "Drop a .zip file here.";
    return;
  }
  selectedZipFile = file;
  $("archiveSummary").hidden = true;
  $("sourceStatus").textContent = `${file.name} selected. Click Analyze ZIP.`;
});
$("jsonFileInput").addEventListener("change", (event) => {
  selectedJsonFiles = [...event.target.files];
  $("sourceStatus").textContent = `${event.target.files.length} file(s) selected. Click Analyze selected JSON.`;
});
$("analyzeUploadBtn").addEventListener("click", () => {
  analyzeSelectedFiles().catch((error) => {
    $("sourceStatus").textContent = error.message;
  });
});
$("graphResetBtn").addEventListener("click", () => {
  graphFocus = { type: "root" };
  renderProductGraph();
});
$("featureSearch").addEventListener("input", () => {
  if (analysis) {
    renderFeatureCards(analysis.products[selectedIndex]);
  }
});
loadAnalysis().catch((error) => {
  $("plainSummary").textContent = error.message;
});
