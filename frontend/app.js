const state = {
  conferences: [],
  filteredConferences: [],
  currentConferenceId: null,
  currentRoleFilter: "全部",
  currentRows: [],
  viewMode: "card",
};

const conferenceSearch = document.querySelector("#conference-search");
const searchList = document.querySelector("#search-list");
const conferenceTitle = document.querySelector("#conference-title");
const conferenceLink = document.querySelector("#conference-link");
const conferenceMeta = document.querySelector("#conference-meta");
const roleTabs = document.querySelector("#role-tabs");
const roleTableBody = document.querySelector("#role-table-body");
const cardsWrap = document.querySelector("#cards-wrap");
const viewTabs = document.querySelector("#view-tabs");
const institutionList = document.querySelector("#institution-list");
const conferenceKpis = document.querySelector("#conference-kpis");
const photoCache = new Map();
const homepageCache = new Map();

function getAvatarUrl(name) {
  const safe = (name || "学者").trim();
  const initials = safe
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join("") || "A";
  const svg = `
  <svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">
    <defs>
      <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#1e3a8a"/>
        <stop offset="100%" stop-color="#0ea5e9"/>
      </linearGradient>
    </defs>
    <rect width="120" height="120" rx="22" fill="url(#g)"/>
    <text x="60" y="70" text-anchor="middle" font-size="46" font-family="Arial, sans-serif" fill="#eaf6ff" font-weight="700">${initials}</text>
  </svg>`;
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
}

function normalizeExternalUrl(rawUrl) {
  if (typeof rawUrl !== "string") {
    return "";
  }
  const trimmed = rawUrl.trim();
  if (!trimmed) {
    return "";
  }
  if (/^https?:\/\//i.test(trimmed)) {
    return trimmed;
  }
  if (/^www\./i.test(trimmed)) {
    return `https://${trimmed}`;
  }
  return "";
}

function isCommitteeLikeUrl(url) {
  const lower = (url || "").toLowerCase();
  return (
    lower.includes("/committees") ||
    lower.includes("/committee") ||
    lower.includes("/organizers") ||
    lower.includes("iclr.cc/conferences/") ||
    lower.includes("neurips.cc/virtual/")
  );
}

function getInstitutionUrl(rawUrl, institutionName) {
  const normalized = normalizeExternalUrl(rawUrl);
  if (normalized) {
    return normalized;
  }
  return `https://www.google.com/search?q=${encodeURIComponent(institutionName)}`;
}

function getPersonHomepageUrl(rawUrl, personName) {
  const normalized = normalizeExternalUrl(rawUrl);
  if (normalized && !isCommitteeLikeUrl(normalized)) {
    return normalized;
  }
  return `https://www.google.com/search?q=${encodeURIComponent(`${personName} homepage`)}`;
}

function getSourceUrl(rawUrl, roleType, personName) {
  const normalized = normalizeExternalUrl(rawUrl);
  if (normalized) {
    return normalized;
  }
  return `https://www.google.com/search?q=${encodeURIComponent(`${personName} ${roleType} conference`)}`;
}

async function api(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`Request failed: ${path}`);
  }
  return response.json();
}

function renderSearchList() {
  if (!state.filteredConferences.length) {
    searchList.innerHTML = `<div class="search-item"><strong>没有匹配会议</strong><small>请更换关键词</small></div>`;
    return;
  }

  searchList.innerHTML = state.filteredConferences
    .map(
      (conference) => `
        <button class="search-item ${conference.id === state.currentConferenceId ? "active" : ""}" data-conference-id="${conference.id}" type="button">
          <strong>${conference.acronym} ${conference.year}</strong>
          <small>${conference.name}</small>
          <small>${conference.role_count} 条职位记录 / ${conference.institution_count} 所高校</small>
        </button>
      `,
    )
    .join("");
}

function renderConferenceMeta(conference) {
  const items = [
    { label: "会议名称", value: conference.name },
    { label: "会议领域", value: conference.field },
    { label: "会议级别", value: conference.rank_label },
    { label: "数据说明", value: conference.summary },
  ];

  conferenceMeta.innerHTML = items
    .map(
      (item) => `
        <article class="meta-chip">
          <span>${item.label}</span>
          <strong>${item.value}</strong>
        </article>
      `,
    )
    .join("");
}

function renderRoleTabs(roles) {
  const entries = Object.entries(roles || {});
  if (!entries.length) {
    roleTabs.innerHTML = "";
    return;
  }

  const tabs = [{ key: "全部", count: entries.reduce((sum, [, people]) => sum + people.length, 0) }].concat(
    entries.map(([roleType, people]) => ({ key: roleType, count: people.length })),
  );

  roleTabs.innerHTML = tabs
    .map(
      (tab) => `
      <button class="role-tab ${tab.key === state.currentRoleFilter ? "active" : ""}" data-role-tab="${tab.key}" type="button">
        ${tab.key} (${tab.count})
      </button>
      `,
    )
    .join("");
}

function renderRoleTable(roles) {
  const entries = Object.entries(roles || {});
  if (!entries.length) {
    roleTableBody.innerHTML = `<tr><td colspan="7" class="empty-cell">该会议暂未收录公开职位信息。</td></tr>`;
    cardsWrap.innerHTML = `<div class="empty-state">该会议暂未收录公开职位信息。</div>`;
    state.currentRows = [];
    return;
  }

  state.currentRows = entries
    .flatMap(([roleType, people]) =>
      people.map((item) => ({ ...item, roleType })),
    )
    .sort((a, b) => {
      if (a.roleType === b.roleType) {
        return a.person_name.localeCompare(b.person_name);
      }
      return a.roleType.localeCompare(b.roleType);
    });

  const visibleRows =
    state.currentRoleFilter === "全部"
      ? state.currentRows
      : state.currentRows.filter((item) => item.roleType === state.currentRoleFilter);

  renderVisibleRows(visibleRows);

  if (!visibleRows.length) {
    roleTableBody.innerHTML = `<tr><td colspan="7" class="empty-cell">该职位分类暂无数据。</td></tr>`;
    cardsWrap.innerHTML = `<div class="empty-state">该职位分类暂无数据。</div>`;
    return;
  }
  hydrateRealPhotos();
  hydrateHomepages();
}

function renderVisibleRows(rows) {
  cardsWrap.innerHTML = rows
    .map(
      (item) => `
      <article class="person-card">
        <div class="person-card-head">
          <img
            class="avatar-lg person-photo"
            data-person-id="${item.person_id}"
            src="${getAvatarUrl(item.person_name)}"
            alt="${item.person_name}"
            loading="lazy"
          />
          <div class="person-card-title">
            <strong>${item.person_name}</strong>
            <span>${item.roleType}</span>
          </div>
          <span class="confidence">${Math.round(item.confidence_score * 100)}%</span>
        </div>
        <div class="person-card-body">
          <p>${item.title}</p>
          <p><a class="unit-link" href="${getInstitutionUrl(item.institution_homepage_url, item.institution_name)}" target="_blank" rel="noreferrer">${item.institution_name}</a> · ${item.institution_country}</p>
        </div>
        <div class="person-card-actions">
          <a class="table-link person-home-link" data-person-id="${item.person_id}" href="${getPersonHomepageUrl(item.homepage_url, item.person_name)}" target="_blank" rel="noreferrer">个人主页</a>
          <a class="table-link" href="${getSourceUrl(item.source_url, item.roleType, item.person_name)}" target="_blank" rel="noreferrer">职位来源</a>
        </div>
      </article>
      `,
    )
    .join("");

  roleTableBody.innerHTML = rows
    .map(
      (item) => `
      <tr>
        <td>
          <div class="person-cell">
            <img
              class="avatar-img person-photo"
              data-person-id="${item.person_id}"
              src="${getAvatarUrl(item.person_name)}"
              alt="${item.person_name}"
              loading="lazy"
            />
            <div>
              <strong>${item.person_name}</strong>
              <small>${item.title}</small>
            </div>
          </div>
        </td>
        <td><span class="match-badge"><i></i>${Math.round(item.confidence_score * 100)}%</span></td>
        <td><a class="table-link person-home-link" data-person-id="${item.person_id}" href="${getPersonHomepageUrl(item.homepage_url, item.person_name)}" target="_blank" rel="noreferrer">主页</a></td>
        <td><a class="table-link" href="${getInstitutionUrl(item.institution_homepage_url, item.institution_name)}" target="_blank" rel="noreferrer">${item.institution_name}</a></td>
        <td>${item.roleType}</td>
        <td><a class="table-link" href="${getSourceUrl(item.source_url, item.roleType, item.person_name)}" target="_blank" rel="noreferrer">来源</a></td>
        <td>${item.institution_country}</td>
      </tr>
      `,
    )
    .join("");
}

async function hydrateRealPhotos() {
  const avatars = document.querySelectorAll(".person-photo[data-person-id]");
  const personIds = [...new Set([...avatars].map((img) => img.dataset.personId).filter(Boolean))];
  if (!personIds.length) {
    return;
  }

  const tasks = personIds.map(async (personId) => {
    if (photoCache.has(personId)) {
      return;
    }
    try {
      const payload = await api(`/api/people/${personId}/photo`);
      photoCache.set(personId, normalizeExternalUrl(payload.photo_url));
    } catch {
      photoCache.set(personId, "");
    }
  });

  await Promise.allSettled(tasks);
  avatars.forEach((img) => {
    const personId = img.dataset.personId;
    const photoUrl = personId ? photoCache.get(personId) : "";
    if (photoUrl) {
      img.src = photoUrl;
    }
    img.addEventListener(
      "error",
      () => {
        img.src = getAvatarUrl(img.alt || personId || "profile");
      },
      { once: true },
    );
  });
}

async function hydrateHomepages() {
  const links = document.querySelectorAll(".person-home-link[data-person-id]");
  const personIds = [...new Set([...links].map((link) => link.dataset.personId).filter(Boolean))];
  if (!personIds.length) {
    return;
  }

  const tasks = personIds.map(async (personId) => {
    if (homepageCache.has(personId)) {
      return;
    }
    try {
      const payload = await api(`/api/people/${personId}/homepage`);
      homepageCache.set(personId, normalizeExternalUrl(payload.homepage_url));
    } catch {
      homepageCache.set(personId, "");
    }
  });

  await Promise.allSettled(tasks);
  links.forEach((link) => {
    const personId = link.dataset.personId;
    const homepageUrl = personId ? homepageCache.get(personId) : "";
    if (homepageUrl && !isCommitteeLikeUrl(homepageUrl)) {
      link.href = homepageUrl;
    }
  });
}

function renderInstitutionList(institutions) {
  if (!institutions?.length) {
    institutionList.innerHTML = `<div class="empty-state">该会议暂无高校统计。</div>`;
    return;
  }

  institutionList.innerHTML = institutions
    .map(
      (item) => `
        <article class="inst-item">
          <strong><a class="table-link" href="${getInstitutionUrl(item.homepage_url, item.name)}" target="_blank" rel="noreferrer">${item.name}</a></strong>
          <small>关联职位人数：${item.role_count}</small>
        </article>
      `,
    )
    .join("");
}

async function loadConference(conferenceId) {
  const detail = await api(`/api/conferences/${conferenceId}`);
  state.currentConferenceId = conferenceId;
  state.currentRoleFilter = "全部";
  renderSearchList();
  conferenceTitle.textContent = `${detail.acronym} ${detail.year}`;
  conferenceLink.href = detail.official_url;
  conferenceKpis.innerHTML = `
    <article class="kpi">
      <span>职位类别</span>
      <strong>${Object.keys(detail.roles || {}).length}</strong>
    </article>
    <article class="kpi">
      <span>职位人数</span>
      <strong>${Object.values(detail.roles || {}).reduce((sum, arr) => sum + arr.length, 0)}</strong>
    </article>
    <article class="kpi">
      <span>高校数量</span>
      <strong>${detail.institutions?.length || 0}</strong>
    </article>
  `;
  renderConferenceMeta(detail);
  renderRoleTabs(detail.roles);
  renderRoleTable(detail.roles);
  renderInstitutionList(detail.institutions);
}

function filterConferences(keyword) {
  const text = keyword.trim().toLowerCase();
  if (!text) {
    state.filteredConferences = [...state.conferences];
    return;
  }

  state.filteredConferences = state.conferences.filter((item) => {
    const full = `${item.acronym} ${item.name} ${item.field} ${item.year}`.toLowerCase();
    return full.includes(text);
  });
}

async function boot() {
  const conferences = await api("/api/conferences");
  state.conferences = conferences.items || [];
  state.filteredConferences = [...state.conferences];
  renderSearchList();

  if (state.conferences.length) {
    await loadConference(state.conferences[0].id);
  }
}

conferenceSearch.addEventListener("input", () => {
  filterConferences(conferenceSearch.value);
  renderSearchList();
});

searchList.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-conference-id]");
  if (!button) {
    return;
  }
  await loadConference(button.dataset.conferenceId);
});

roleTabs.addEventListener("click", (event) => {
  const button = event.target.closest("[data-role-tab]");
  if (!button) {
    return;
  }
  state.currentRoleFilter = button.dataset.roleTab;

  const tabs = roleTabs.querySelectorAll(".role-tab");
  tabs.forEach((tab) => {
    tab.classList.toggle("active", tab.dataset.roleTab === state.currentRoleFilter);
  });

  const visibleRows =
    state.currentRoleFilter === "全部"
      ? state.currentRows
      : state.currentRows.filter((item) => item.roleType === state.currentRoleFilter);
  renderVisibleRows(visibleRows);

  if (!visibleRows.length) {
    roleTableBody.innerHTML = `<tr><td colspan="7" class="empty-cell">该职位分类暂无数据。</td></tr>`;
    cardsWrap.innerHTML = `<div class="empty-state">该职位分类暂无数据。</div>`;
    return;
  }
  hydrateRealPhotos();
  hydrateHomepages();
});

viewTabs.addEventListener("click", (event) => {
  const button = event.target.closest("[data-view]");
  if (!button) {
    return;
  }
  state.viewMode = button.dataset.view;
  viewTabs.querySelectorAll(".view-tab").forEach((tab) => {
    tab.classList.toggle("active", tab.dataset.view === state.viewMode);
  });
  document.body.classList.toggle("table-mode", state.viewMode === "table");
});

boot().catch((error) => {
  console.error(error);
  conferenceTitle.textContent = "页面加载失败";
  roleTableBody.innerHTML = `<tr><td colspan="7" class="empty-cell">请检查后端服务是否已启动。</td></tr>`;
});
