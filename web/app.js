
const DATA_URL = "../data/signals.json";

const signalsElement = document.getElementById("signals");
const statusElement = document.getElementById("status");
const searchElement = document.getElementById("search");
const categoryElement = document.getElementById("category");
const sortElement = document.getElementById("sort");

let allSignals = [];

function formatDate(value) {
  if (!value) return "Date unavailable";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleDateString(undefined, {
    year: "numeric", month: "short", day: "numeric"
  });
}

function render() {
  const query = searchElement.value.trim().toLowerCase();
  const category = categoryElement.value;

  let filtered = allSignals.filter(item => {
    const matchesCategory =
      category === "all" || item.category === category;

    const searchable = [
      item.title, item.summary, item.source, item.category
    ].join(" ").toLowerCase();

    return matchesCategory && searchable.includes(query);
  });

  filtered.sort((a, b) => {
    const first = Date.parse(a.published_at) || 0;
    const second = Date.parse(b.published_at) || 0;
    return sortElement.value === "newest"
      ? second - first : first - second;
  });

  signalsElement.replaceChildren();
  document.getElementById("result-count").textContent =
    `${filtered.length} results`;

  for (const item of filtered) {
    const article = document.createElement("article");
    article.className = "signal";

    const meta = document.createElement("div");
    meta.className = "signal-meta";

    const tag = document.createElement("span");
    tag.className = "category-tag";
    tag.textContent = item.category || "uncategorized";

    const source = document.createElement("span");
    source.textContent = item.source || "Unknown source";

    const date = document.createElement("span");
    date.textContent = formatDate(item.published_at);

    meta.append(tag, source, date);

    const title = document.createElement("h3");
    title.textContent = item.title || "Untitled signal";

    const summary = document.createElement("p");
    summary.textContent = (item.summary || "").replace(/<[^>]*>/g, "").slice(0, 400);

    article.append(meta, title, summary);

    if (item.url) {
      try {
        const url = new URL(item.url);
        if (url.protocol === "https:" || url.protocol === "http:") {
          const link = document.createElement("a");
          link.className = "read-more";
          link.href = url.href;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
          link.textContent = "Read original article ↗";
          article.append(link);
        }
      } catch {
        // Ignore invalid article URLs.
      }
    }

    signalsElement.append(article);
  }

  statusElement.hidden = filtered.length > 0;
  if (filtered.length === 0) {
    statusElement.textContent = allSignals.length
      ? "No signals match your filters."
      : "No signals available yet.";
  }
}

async function loadSignals() {
  try {
    const response = await fetch(DATA_URL, { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    const data = await response.json();
    if (!Array.isArray(data)) throw new Error("Invalid signals JSON format");

    allSignals = data;

    const categories = [...new Set(
      allSignals.map(item => item.category).filter(Boolean)
    )].sort();

    for (const value of categories) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = value;
      categoryElement.append(option);
    }

    document.getElementById("total-count").textContent = allSignals.length;
    document.getElementById("category-count").textContent = categories.length;
    document.getElementById("updated-at").textContent =
      new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

    statusElement.hidden = false;
    render();
  } catch (error) {
    statusElement.hidden = false;
    statusElement.className = "status error";
    statusElement.textContent =
      `Unable to load signals: ${error.message}. Check the data file and deployment path.`;
  }
}

searchElement.addEventListener("input", render);
categoryElement.addEventListener("change", render);
sortElement.addEventListener("change", render);

loadSignals();
