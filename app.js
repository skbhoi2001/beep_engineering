const cityAliases = {
  bangalore: "Bengaluru",
  gurgaon: "Gurugram",
  delhi: "New Delhi",
  "navi mumbai": "Mumbai",
};

const searchInput = document.querySelector("#search");
const citySelect = document.querySelector("#city");
const jobsContainer = document.querySelector("#jobs");
const resultCount = document.querySelector("#result-count");

let jobs = [];

function normalizeCity(city) {
  const cleaned = city.trim();
  return (
    cityAliases[cleaned.toLowerCase()] ||
    cleaned
      .toLowerCase()
      .replace(/\b\w/g, (character) => character.toUpperCase())
  );
}

function minimumYears(experience) {
  const text = experience.toLowerCase();
  if (text.includes("fresher") || text.includes("intern")) return 0;

  const numbers = text.match(/\d+/g);
  return numbers ? Number(numbers[0]) : null;
}

function isFresher(job) {
  const years = minimumYears(job.experience);
  return years !== null && years <= 1;
}

function removeDuplicates(items) {
  const seen = new Set();

  return items.filter((job) => {
    const key = [job.company, job.title, normalizeCity(job.city)]
      .map((value) => value.trim().toLowerCase())
      .join("|");

    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function escapeHtml(value) {
  const element = document.createElement("span");
  element.textContent = value;
  return element.innerHTML;
}

function formatDate(value) {
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value;

  return new Intl.DateTimeFormat("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(date);
}

function render() {
  const query = searchInput.value.trim().toLowerCase();
  const selectedCity = citySelect.value;

  const filtered = jobs.filter((job) => {
    const matchesCity =
      !selectedCity || normalizeCity(job.city) === selectedCity;
    const searchable = `${job.title} ${job.company}`.toLowerCase();
    const matchesQuery = !query || searchable.includes(query);
    return matchesCity && matchesQuery;
  });

  resultCount.textContent = `${filtered.length} ${filtered.length === 1 ? "job" : "jobs"}`;

  if (!filtered.length) {
    jobsContainer.innerHTML = '<p class="status">No matching jobs found.</p>';
    return;
  }

  jobsContainer.innerHTML = filtered
    .map(
      (job) => `
    <article class="job">
      <div>
        <div class="job-topline">
          <h2>${escapeHtml(job.title)}</h2>
          <time class="date" datetime="${escapeHtml(job.posted_on)}">${escapeHtml(formatDate(job.posted_on))}</time>
        </div>
        <p class="company">${escapeHtml(job.company)}</p>
        <div class="meta">
          <span class="tag">${escapeHtml(normalizeCity(job.city))}</span>
          <span class="tag">${escapeHtml(job.experience)}</span>
        </div>
      </div>
      <a class="apply" href="${escapeHtml(job.url)}" target="_blank" rel="noopener noreferrer">View job</a>
    </article>
  `,
    )
    .join("");
}

function populateCities(items) {
  const cities = [
    ...new Set(items.map((job) => normalizeCity(job.city))),
  ].sort();

  for (const city of cities) {
    const option = document.createElement("option");
    option.value = city;
    option.textContent = city;
    citySelect.append(option);
  }
}

async function init() {
  try {
    const response = await fetch("data/jobs.json");
    if (!response.ok) throw new Error("Could not load jobs");

    const sourceJobs = await response.json();
    jobs = removeDuplicates(sourceJobs)
      .filter(isFresher)
      .sort((a, b) => b.posted_on.localeCompare(a.posted_on));

    populateCities(jobs);
    render();
  } catch (error) {
    jobsContainer.innerHTML =
      '<p class="status">Could not load the feed. Start a local server and try again.</p>';
    resultCount.textContent = "";
  }
}

searchInput.addEventListener("input", render);
citySelect.addEventListener("change", render);

init();
