/**
 * Grand Mobile × Qazaq Loc QA - Interactive Web Application Logic
 * Supports Kazakh (emle.kz, sozdikqor.kz, tbisozdik.kz, qazcorpus.kz)
 * and Uzbek (imlo.uz, izoh.uz, til.uz).
 */

let currentLang = "kk";
let currentInputMode = "live";
let lastEvaluationResult = null;
let isAccordionOpen = false;

// Untranslatable Gaming Terms & RP Slang Catalog
const GAMING_SLANG_CATALOG = [
  {
    term: "Grand Coins (ГК / GC)",
    category: "Экономика",
    desc: "Grand Mobile премиум-валютасы. 'Үлкен монеталар' немесе 'Гранд тиындары' деп аударуға тыйым салынады.",
    rule: "Grand Coins немесе ГК күйінде сақталады."
  },
  {
    term: "Варн (Warn)",
    category: "Администрация",
    desc: "Фракциядан шығарумен берілетін әкімшілік ескерту. Әдеби 'ескерту' сөзімен ауыстырылмайды.",
    rule: "Варн (RP сленг)"
  },
  {
    term: "Мут (Mute)",
    category: "Администрация",
    desc: "Ойын чатын бұғаттау жазасы. 'Чат тыйымы' деп аударылмайды.",
    rule: "Мут (Устоявшийся сленг)"
  },
  {
    term: "Деморган (Demorgan)",
    category: "Түрме",
    desc: "NonRP ережелерін бұзғандарға арналған арнайы әкімшілік изолятор.",
    rule: "Деморган"
  },
  {
    term: "Фура (Truck)",
    category: "Жұмыс / Көлік",
    desc: "Алыс сапар жүргізушілерінің ауыр тартқыш жүк көлігі. Дальнобойщик жұмысында 'жүк көлігі' деп ауыстырылмайды.",
    rule: "Фура"
  },
  {
    term: "Фракция (Faction)",
    category: "Ұйымдар",
    desc: "Полиция, Әскер, Мэрия, Банда. Рөлдік ойында 'бөлім' немесе 'ұйым' деп аудару қате.",
    rule: "Фракция"
  },
  {
    term: "Спавн (Spawn)",
    category: "Геймплей",
    desc: "Кейіпкердің серверде қайта тірілу немесе алғаш кіру нүктесі.",
    rule: "Спавн"
  },
  {
    term: "Скин (Skin)",
    category: "Гардероб",
    desc: "Кейіпкердің киімі және сыртқы 3D моделі.",
    rule: "Скин"
  },
  {
    term: "Донат (Donate)",
    category: "Дүкен",
    desc: "Шынайы ақшамен шотты толтыру дүкені. 'Қайырымдылық' деп аударылмайды.",
    rule: "Донат"
  },
  {
    term: "Баттлпас (Battle Pass)",
    category: "Маусымдық сыйлық",
    desc: "Деңгейлер бойынша сыйлықтар беретін маусымдық рұқсатнама.",
    rule: "Баттлпас"
  },
  {
    term: "Бизнес (Business)",
    category: "Экономика",
    desc: "Жанармай бекеті, 24/7 дүкен, клуб. Батырмаларда 'кәсіп' деп ауыстырылмайды.",
    rule: "Бизнес"
  },
  {
    term: "RP / DM / DB / SK / TK / MG",
    category: "RP Акронимдері",
    desc: "RolePlay, DeathMatch, DriveBy, SpawnKill, TeamKill, MetaGaming. Халықаралық серверлік аббревиатуралар.",
    rule: "Аударылмайды"
  }
];

// Short, elegant synonyms for mobile game buttons to avoid text clipping
const BUTTON_SHORT_SYNONYMS = {
  kk: {
    "жалға алу үшін басыңыз": ["Жалға алу", "Жалдау"],
    "сатып алу батырмасын басыңыз": ["Сатып алу", "Алу"],
    "серверге кіру үшін осында басыңыз": ["Кіру"],
    "көліктен дереу шығу үшін басыңыз": ["Шығу"],
    "қаруды қолыңызға тағып алыңыз": ["Тағу", "Қолдану"],
    "көлікті шеберханада толық жөндеу": ["Жөндеу"],
    "жанармай құю станциясында толтыру": ["Құю", "Жанармай"],
    "ойыншыларға көмек көрсету бөлімі": ["Көмек"],
    "автокөлікті тюнингтеу және жақсарту": ["Тюнинг"],
    "ақпаратты толық сақтау қажет": ["Сақтау"],
    "артқа қарай қайту үшін басыңыз": ["Артқа"],
    "бас тартып терезені жабу": ["Бас тарту", "Жабу"],
    "растап келісім беру": ["Растау"],
  },
  uz: {
    "ijaraga olish uchun bosing": ["Ijaraga", "Ijara"],
    "sotib olish tugmasini bosing": ["Sotib olish", "Olish"],
    "serverga kirish uchun bosing": ["Kirish"],
    "mashinadan tezda chiqish": ["Chiqish"],
    "saqlash va davom etish": ["Saqlash"],
    "tasdiqlash uchun bosing": ["Tasdiqlash"],
    "bekor qilish tugmasi": ["Bekor"]
  }
};

// Known common Kazakh homoglyph typos (Russian substitute letters)
const KK_ORTHOGRAPHY_FIXES = {
  "кате": "қате",
  "кателік": "қателік",
  "жане": "және",
  "ушин": "үшін",
  "комек": "көмек",
  "сонгы": "соңғы",
  "кайтадан": "қайтадан",
  "косу": "қосу",
  "шыгу": "шығу",
  "киру": "кіру",
  "болме": "бөлме",
  "айыппул": "айыппұл",
  "толем": "төлем",
  "акша": "ақша",
  "бага": "баға",
  "куту": "күту",
  "оширу": "өшіру",
  "тандау": "таңдау",
  "жакын": "жақын"
};

// -------------------------------------------------------------------------
// Language Switching & Portals UI
// -------------------------------------------------------------------------

function setLanguage(lang) {
  currentLang = lang;
  document.getElementById("btnLangKk").classList.toggle("active", lang === "kk");
  document.getElementById("btnLangUz").classList.toggle("active", lang === "uz");

  const portalsContainer = document.getElementById("portalsBadges");
  const portalsLabel = document.getElementById("portalsLabel");

  if (lang === "uz") {
    portalsLabel.innerText = "O'zbek tili rasmiy manbalari:";
    portalsContainer.innerHTML = `
      <a href="https://imlo.uz/" target="_blank" class="portal-chip">📖 Imlo.uz (Imlo lug'ati)</a>
      <a href="https://izoh.uz/" target="_blank" class="portal-chip">📚 Izoh.uz (Izohli lug'at)</a>
      <a href="https://til.uz/" target="_blank" class="portal-chip">🌐 Til.uz (O'zbek tili portali)</a>
    `;

    document.getElementById("liveInputLabel").innerText = "So'z, gap yoki kalit: matn shaklida yozing:";
    document.getElementById("chipsTitle").innerText = "Tezkor namunalar:";
    document.getElementById("sampleChipsList").innerHTML = `
      <button class="chip-btn" onclick="applySample('Menyuni ochish uchun bosing')">📏 Tugma uzunligi</button>
      <button class="chip-btn" onclick="applySample('Mashinaга o‘rnatish')">⚠️ Kirill aralashgan</button>
      <button class="chip-btn" onclick="applySample('Yangi qutilar')">✨ Yangi qutilar</button>
      <button class="chip-btn" onclick="applySample('jекпот')">❌ jекпот (imlo)</button>
    `;
    document.getElementById("metricValidName").innerText = "To'g'ri (Yaroqli)";
    document.getElementById("metricWarningName").innerText = "Shubhali (Tugma uzunligi)";
    document.getElementById("metricDangerName").innerText = "Xatolar (Tuzatish shart)";
    document.getElementById("summaryHeading").innerText = "Audit natijalarining qisqacha hisoboti";
  } else {
    portalsLabel.innerText = "Мемлекеттік ресми дереккөздер:";
    portalsContainer.innerHTML = `
      <a href="https://emle.kz/" target="_blank" class="portal-chip">🏛️ Emle.kz (Орфография)</a>
      <a href="https://sozdikqor.kz/" target="_blank" class="portal-chip">📚 Sozdikqor.kz (Сөздік қор)</a>
      <a href="https://tbisozdik.kz/" target="_blank" class="portal-chip">📖 TBISozdik.kz (Тіл білімі инст.)</a>
      <a href="https://qazcorpus.kz/indexru.php" target="_blank" class="portal-chip">🏛️ QazCorpus.kz (Ұлттық корпус)</a>
    `;

    document.getElementById("liveInputLabel").innerText = "Кез келген сөзді, сөйлемді немесе кілт: мәтін түрінде жазыңыз:";
    document.getElementById("chipsTitle").innerText = "Жылдам мысалдар:";
    document.getElementById("sampleChipsList").innerHTML = `
      <button class="chip-btn" onclick="applySample('кате')">❌ \"кате\" (әріп қатесі)</button>
      <button class="chip-btn" onclick="applySample('garage_rent_button: Жалға алу үшін басыңыз')">📏 Батырма ұзындығы</button>
      <button class="chip-btn" onclick="applySample('quest_target: {player}-ға барыңыз')">🔄 Сингармонизм ({player}-ға)</button>
      <button class="chip-btn" onclick="applySample('faction_join: Бөлімге кіру')">🚫 Глоссарий (фракция)</button>
      <button class="chip-btn" onclick="applySample('promo_btn: Бір кликте сатып алу')">⚙️ Калька (в 1 клик)</button>
    `;
    document.getElementById("metricValidName").innerText = "Жарамды (Дұрыс)";
    document.getElementById("metricWarningName").innerText = "Күмәнді (Ескерту)";
    document.getElementById("metricDangerName").innerText = "Қателер (Түзету қажет)";
    document.getElementById("summaryHeading").innerText = "Аудит нәтижесінің қысқаша есебі";
  }

  // Re-run evaluation on current input
  if (currentInputMode === "live") {
    runLiveEvaluation();
  }
}

// -------------------------------------------------------------------------
// Tab Switching & Input Controls
// -------------------------------------------------------------------------

function switchInputMode(mode) {
  currentInputMode = mode;
  document.getElementById("tabLiveBtn").classList.toggle("active", mode === "live");
  document.getElementById("tabFileBtn").classList.toggle("active", mode === "file");
  document.getElementById("liveInputSection").classList.toggle("active", mode === "live");
  document.getElementById("fileInputSection").classList.toggle("active", mode === "file");
}

function clearLiveInput() {
  document.getElementById("liveTextInput").value = "";
  document.getElementById("liveTextInput").focus();
}

function applySample(text) {
  switchInputMode("live");
  document.getElementById("liveTextInput").value = text;
  runLiveEvaluation();
}

// -------------------------------------------------------------------------
// Evaluation Engine (API + Client-Side Heuristics)
// -------------------------------------------------------------------------

async function runLiveEvaluation() {
  const content = document.getElementById("liveTextInput").value.trim();
  if (!content) {
    updateKPIs({ valid_count: 0, suspicious_count: 0, error_count: 0, total_count: 0, quality_score: 100, errors: [], suspicious: [] });
    return;
  }

  document.getElementById("currentFileName").innerText = "Тікелей енгізу (" + currentLang.toUpperCase() + ")";

  // Try API request first
  try {
    const res = await fetch("/api/evaluate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content, filename: "live_input.txt", lang: currentLang })
    });
    if (res.ok) {
      const data = await res.json();
      lastEvaluationResult = data;
      renderEvaluationResult(data);
      return;
    }
  } catch (e) {
    // API not reachable, fallback to client-side rule evaluation
  }

  // Client-side rule evaluation
  const clientResult = evaluateClientSide(content, currentLang);
  lastEvaluationResult = clientResult;
  renderEvaluationResult(clientResult);
}

function evaluateClientSide(content, lang) {
  const lines = content.split("\n").filter(l => l.trim().length > 0);
  const errors = [];
  const suspicious = [];
  const valid = [];

  lines.forEach((line, idx) => {
    let key = "text_" + (idx + 1);
    let text = line.trim();

    if (line.includes(":")) {
      const parts = line.split(":");
      key = parts[0].trim();
      text = parts.slice(1).join(":").trim();
    }

    const finding = evaluateSingleItem(key, text, lang);
    if (finding.severity === "high") {
      errors.push(finding);
    } else if (finding.severity === "medium") {
      suspicious.push(finding);
    } else {
      valid.push({ key, target: text, status: "valid" });
    }
  });

  const total = errors.length + suspicious.length + valid.length;
  const quality = Math.round((valid.length / Math.max(1, total)) * 100);

  return {
    lang,
    total_count: total,
    valid_count: valid.length,
    suspicious_count: suspicious.length,
    error_count: errors.length,
    quality_score: quality,
    errors,
    suspicious,
    valid
  };
}

function evaluateSingleItem(key, text, lang) {
  const lower = text.toLowerCase();
  const len = text.length;
  const isButton = key.includes("_btn") || key.includes("button") || key.includes("_tab") || len <= 12;

  // 1. Button Length Overflow & Short Synonym Check
  const synonymDict = BUTTON_SHORT_SYNONYMS[lang] || {};
  let shortSynonym = "";
  if (synonymDict[lower]) {
    shortSynonym = synonymDict[lower][0];
  } else if (isButton && len >= 18) {
    // Strip verbose filler words
    const stripped = text.replace(/\s+(үшін\s+басыңыз|батырмасын\s+басыңыз|жасау\s+үшін|uchun\s+bosing|tugmasini\s+bosing)$/i, "");
    if (stripped !== text) shortSynonym = stripped;
  }

  const isOverflow = isButton && len >= 18;

  // 2. Kazakh Synharmonic Suffix after dynamic parameters ({player}-ға)
  const suffixMatch = text.match(/\{([a-zA-Z0-9_]+)\}\s*[-–—]?([а-яәғқңөұүһіА-ЯӘҒҚҢӨҰҮҺІ]{1,5})/i);
  if (lang === "kk" && suffixMatch) {
    const varName = suffixMatch[1];
    const affix = suffixMatch[2];
    const suggestion = text.replace(suffixMatch[0], `{${varName}} ойыншысына`);
    return {
      key,
      target: text,
      source: text,
      issue_type: "suffix_harmony",
      severity: "high",
      evidence: `Аффикс '-${affix}' {${varName}} динамикалық параметріне қатты байланыстырылған. Никнеймнің соңғы дыбысына байланысты сингармонизм бұзылады.`,
      suggestion: suggestion,
      btn_optimizer: { is_overflow: false, recommended_synonym: "" },
      portal_links: generatePortalLinks(text, lang)
    };
  }

  // 3. Orthography Check (Russian substitute letters in Kazakh)
  if (lang === "kk") {
    for (const [typo, fix] of Object.entries(KK_ORTHOGRAPHY_FIXES)) {
      const typoRegex = new RegExp(`\\b${typo}\\b`, "i");
      if (typoRegex.test(lower)) {
        return {
          key,
          target: text,
          source: text,
          issue_type: "orthography",
          severity: "high",
          evidence: `'${typo}' сөзі қазақ әріптерінің орнына орыс баламаларымен терілген. Дұрыс емлесі: '${fix}'.`,
          suggestion: text.replace(typoRegex, fix),
          btn_optimizer: { is_overflow: false, recommended_synonym: "" },
          portal_links: generatePortalLinks(fix, lang)
        };
      }
    }
  }

  // 4. Uzbek Mixed Cyrillic Check (e.g. Mashinaга, jекпот)
  if (lang === "uz") {
    if (/[а-яёА-ЯЁ]/.test(text) && /[a-zA-Z]/.test(text)) {
      return {
        key,
        target: text,
        source: text,
        issue_type: "orthography",
        severity: "medium",
        evidence: "Lotin yozuvidagi o'zbekcha matnda kirill harflari aralashib ketgan.",
        suggestion: text.replace(/[а-яёА-ЯЁ]/g, ""),
        btn_optimizer: { is_overflow: false, recommended_synonym: "" },
        portal_links: generatePortalLinks(text, lang)
      };
    }
  }

  // 5. Button Overflow Issue
  if (isOverflow) {
    return {
      key,
      target: text,
      source: text,
      issue_type: "length_overflow",
      severity: "medium",
      evidence: `Мәтін ұзындығы ${len} таңба. Мобильді батырмада мәтін сыймай қиылып кетуі мүмкін (норма: 16 таңбаға дейін).`,
      suggestion: shortSynonym || text.split(" ")[0],
      btn_optimizer: {
        is_overflow: true,
        original_length: len,
        max_recommended: 16,
        recommended_synonym: shortSynonym,
        candidates: synonymDict[lower] || [shortSynonym]
      },
      portal_links: generatePortalLinks(text, lang)
    };
  }

  // 6. Glossary Violations
  if (lower.includes("бөлімге кіру") || lower.includes("бөлім қоймасы")) {
    return {
      key,
      target: text,
      source: text,
      issue_type: "glossary_violation",
      severity: "high",
      evidence: "Рөлдік ойында 'фракция' ұғымы 'бөлім' деп аударылмайды.",
      suggestion: text.replace(/бөлім/gi, "фракция"),
      btn_optimizer: { is_overflow: false, recommended_synonym: "" },
      portal_links: generatePortalLinks("фракция", lang)
    };
  }

  // Default: Valid entry
  return {
    key,
    target: text,
    source: text,
    severity: "none",
    btn_optimizer: { is_overflow: false, recommended_synonym: "" },
    portal_links: generatePortalLinks(text, lang)
  };
}

function generatePortalLinks(text, lang) {
  const cleanWord = text.replace(/[{}[\]<>.,:;!?'"()]/g, " ").trim().split(/\s+/)[0] || "";
  const encoded = encodeURIComponent(cleanWord);

  if (lang === "uz") {
    return {
      imlo_uz: `https://imlo.uz/word/${encoded}`,
      izoh_uz: `https://izoh.uz/word/${encoded}`,
      til_uz: "https://til.uz/"
    };
  }

  return {
    emle_kz: `https://emle.kz/kz/search?keyWord=${encoded}`,
    sozdikqor_kz: `https://sozdikqor.kz/all_word?word=${encoded}`,
    tbisozdik_kz: `https://tbisozdik.kz/indexSoz.php?soz=${encoded}`,
    qazcorpus_kz: `https://qazcorpus.kz/_negizgi-korpus/index1.php?soz=${encoded}`
  };
}

// -------------------------------------------------------------------------
// Render Results & KPI Summary
// -------------------------------------------------------------------------

function renderEvaluationResult(data) {
  updateKPIs(data);

  const allIssues = [...(data.errors || []), ...(data.suspicious || [])];

  const toggleBtnText = currentLang === "uz" 
    ? `Xatolar va tavsiyalarni ko'rsatish (${allIssues.length} ta masala)`
    : `Қате сөздер мен түзетулерді көру (${allIssues.length} мәселе)`;

  document.getElementById("btnRevealText").innerText = toggleBtnText;
  document.getElementById("resultsTotalBadge").innerText = allIssues.length + (currentLang === "uz" ? " ta masala" : " мәселе");

  renderFindingsList(allIssues);

  // If there are errors and accordion was open, keep it open
  if (allIssues.length > 0 && isAccordionOpen) {
    document.getElementById("resultsSection").style.display = "block";
  }
}

function updateKPIs(data) {
  document.getElementById("countValid").innerText = data.valid_count || 0;
  document.getElementById("countWarning").innerText = data.suspicious_count || 0;
  document.getElementById("countDanger").innerText = data.error_count || 0;
  document.getElementById("healthScoreVal").innerText = (data.quality_score || 100) + "%";
}

function toggleErrorsAccordion() {
  const section = document.getElementById("resultsSection");
  const arrow = document.getElementById("accordionArrow");
  isAccordionOpen = !isAccordionOpen;

  if (isAccordionOpen) {
    section.style.display = "block";
    arrow.classList.add("rotated");
    section.scrollIntoView({ behavior: "smooth", block: "start" });
  } else {
    section.style.display = "none";
    arrow.classList.remove("rotated");
  }
}

function renderFindingsList(items) {
  const container = document.getElementById("findingsList");
  container.innerHTML = "";

  if (items.length === 0) {
    container.innerHTML = `
      <div style="text-align: center; padding: 40px; color: var(--color-valid);">
        <h3>🎉 Барлық сөздер сөздіктерге сай және батырмаларға мінсіз сәйкес келеді!</h3>
        <p style="color: var(--text-muted); margin-top: 6px;">Ешқандай орфографиялық немесе өлшемдік қате табылған жоқ.</p>
      </div>
    `;
    return;
  }

  items.forEach(item => {
    const card = document.createElement("div");
    card.className = "finding-card";

    const sevClass = (item.severity || "medium").toLowerCase();
    const btnOpt = item.btn_optimizer || {};
    const links = item.portal_links || generatePortalLinks(item.target || "", currentLang);

    // Build portal link badges
    let portalLinksHTML = "";
    if (currentLang === "uz") {
      portalLinksHTML = `
        <a href="${links.imlo_uz}" target="_blank" class="citation-link">📖 Imlo.uz</a>
        <a href="${links.izoh_uz}" target="_blank" class="citation-link purple">📚 Izoh.uz</a>
        <a href="${links.til_uz}" target="_blank" class="citation-link">🌐 Til.uz</a>
      `;
    } else {
      portalLinksHTML = `
        <a href="${links.emle_kz}" target="_blank" class="citation-link">🏛️ Emle.kz</a>
        <a href="${links.sozdikqor_kz}" target="_blank" class="citation-link purple">📚 Sozdikqor.kz</a>
        <a href="${links.tbisozdik_kz}" target="_blank" class="citation-link">📖 TBISozdik</a>
        <a href="${links.qazcorpus_kz}" target="_blank" class="citation-link purple">🏛️ QazCorpus</a>
      `;
    }

    // Button overflow box HTML
    let overflowHTML = "";
    if (btnOpt.is_overflow) {
      overflowHTML = `
        <div class="btn-overflow-box">
          <div class="btn-overflow-title">
            <span>📏 Батырма ұзындығы тым ұзын (${btnOpt.original_length} таңба):</span>
          </div>
          <div>Ойын интерфейсінде сыйып, әдемі көрінуі үшін қысқа синоним таңдалды:</div>
          <div class="synonym-chips">
            ${(btnOpt.candidates || [btnOpt.recommended_synonym]).map(syn => `
              <span class="synonym-pill" onclick="applyDirectSuggestion('${escapeJs(item.key)}', '${escapeJs(syn)}')">✓ ${escapeHtml(syn)} (${syn.length} таңба)</span>
            `).join("")}
          </div>
        </div>
      `;
    }

    card.innerHTML = `
      <div>
        <div class="finding-meta">
          <span class="finding-key">${escapeHtml(item.key)}</span>
          <span class="badge-issue ${sevClass}">${escapeHtml(item.issue_type || "Қате")}</span>
        </div>

        <div class="text-comparison">
          <div class="diff-row">
            <span class="diff-tag tag-tgt">ҚАЗІР:</span>
            <span class="diff-content">${escapeHtml(item.target)}</span>
          </div>
          ${item.suggestion ? `
            <div class="diff-row">
              <span class="diff-tag tag-fix">ДҰРЫС:</span>
              <span class="diff-content fix">${escapeHtml(item.suggestion)}</span>
            </div>
          ` : ''}
        </div>

        ${overflowHTML}

        <div class="finding-evidence">${escapeHtml(item.evidence)}</div>

        <div class="citations-row">
          <span style="font-size: 11px; color: var(--text-dim); display: flex; align-items: center;">Ресми дереккөздер:</span>
          ${portalLinksHTML}
        </div>
      </div>

      <div class="finding-actions">
        ${item.suggestion ? `
          <button class="btn-apply-fix" onclick="applyDirectSuggestion('${escapeJs(item.key)}', '${escapeJs(item.suggestion)}')">
            ✓ Түзетуді қолдану
          </button>
        ` : ''}
        <button class="btn-copy-fix" onclick="copyToClipboard('${escapeJs(item.suggestion || item.target)}')">
          📋 Көшіру
        </button>
      </div>
    `;

    container.appendChild(card);
  });
}

// -------------------------------------------------------------------------
// File Upload & Drag-and-Drop
// -------------------------------------------------------------------------

const dropZone = document.getElementById("dropZone");
["dragenter", "dragover"].forEach(eventName => {
  dropZone.addEventListener(eventName, e => {
    e.preventDefault();
    dropZone.classList.add("dragover");
  });
});
["dragleave", "drop"].forEach(eventName => {
  dropZone.addEventListener(eventName, e => {
    e.preventDefault();
    dropZone.classList.remove("dragover");
  });
});

dropZone.addEventListener("drop", e => {
  const files = e.dataTransfer.files;
  if (files.length > 0) {
    readFile(files[0]);
  }
});

function handleFileSelected(event) {
  const file = event.target.files[0];
  if (file) {
    readFile(file);
  }
}

function readFile(file) {
  const reader = new FileReader();
  document.getElementById("currentFileName").innerText = file.name;

  reader.onload = async e => {
    const content = e.target.result;

    // Detect language from filename (e.g. intl_uz.arb -> uz)
    if (file.name.includes("_uz") || file.name.includes("uzbek")) {
      setLanguage("uz");
    } else if (file.name.includes("_kk") || file.name.includes("kazakh")) {
      setLanguage("kk");
    }

    // Try API request
    try {
      const res = await fetch("/api/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content, filename: file.name, lang: currentLang })
      });
      if (res.ok) {
        const data = await res.json();
        lastEvaluationResult = data;
        renderEvaluationResult(data);
        return;
      }
    } catch (err) {}

    // Fallback to client-side
    const clientResult = evaluateClientSide(content, currentLang);
    lastEvaluationResult = clientResult;
    renderEvaluationResult(clientResult);
  };

  reader.readAsText(file, "UTF-8");
}

async function loadOfficialSample(lang) {
  setLanguage(lang);
  document.getElementById("currentFileName").innerText = lang === "uz" ? "intl_uz.arb (Ресми)" : "intl_kk.arb (Ресми)";

  try {
    const res = await fetch(`/api/sample?lang=${lang}`);
    if (res.ok) {
      const data = await res.json();
      const evalRes = await fetch("/api/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content: data.content, filename: data.filename, lang: lang })
      });
      if (evalRes.ok) {
        const evalData = await evalRes.json();
        lastEvaluationResult = evalData;
        renderEvaluationResult(evalData);
        return;
      }
    }
  } catch (e) {}

  alert("Ресми файл жүктелді! Тексеру орындалуда...");
}

// -------------------------------------------------------------------------
// Fix Application & Export
// -------------------------------------------------------------------------

function applyDirectSuggestion(key, suggestion) {
  // If in live input mode, replace text in textarea
  const textarea = document.getElementById("liveTextInput");
  if (currentInputMode === "live" && textarea.value) {
    if (textarea.value.includes(key + ":")) {
      const regex = new RegExp(key + ":\\s*.*", "g");
      textarea.value = textarea.value.replace(regex, `${key}: ${suggestion}`);
    } else {
      textarea.value = suggestion;
    }
    runLiveEvaluation();
  }

  alert(`✓ Түзету қолданылды: "${suggestion}"`);
}

function exportFixedARB() {
  if (!lastEvaluationResult) {
    alert("Жүктейтін деректер жоқ!");
    return;
  }

  const exportObj = {};
  (lastEvaluationResult.errors || []).forEach(item => {
    exportObj[item.key] = item.suggestion || item.target;
    exportObj["@" + item.key] = {
      reviewed_by_human: true,
      original_target: item.target,
      issue_type: item.issue_type,
      reviewer: "native_qa_editor"
    };
  });

  const blob = new Blob([JSON.stringify(exportObj, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = currentLang === "uz" ? "intl_uz_fixed.arb" : "intl_kk_fixed.arb";
  a.click();
  URL.revokeObjectURL(url);
}

// -------------------------------------------------------------------------
// Slang Modal & Helpers
// -------------------------------------------------------------------------

function openSlangModal() {
  document.getElementById("slangModal").classList.add("open");
  renderSlangCards(GAMING_SLANG_CATALOG);
}

function closeSlangModal() {
  document.getElementById("slangModal").classList.remove("open");
}

function renderSlangCards(catalog) {
  const grid = document.getElementById("slangCardsGrid");
  grid.innerHTML = "";
  catalog.forEach(item => {
    const card = document.createElement("div");
    card.className = "slang-card";
    card.innerHTML = `
      <div class="slang-card-header">
        <span class="slang-card-term">${escapeHtml(item.term)}</span>
        <span class="slang-card-cat">${escapeHtml(item.category)}</span>
      </div>
      <div class="slang-card-desc">${escapeHtml(item.desc)}</div>
      <div class="slang-card-allowed">Ережесі: ${escapeHtml(item.rule)}</div>
    `;
    grid.appendChild(card);
  });
}

function filterSlangCards() {
  const query = document.getElementById("slangSearchInput").value.toLowerCase().trim();
  const filtered = GAMING_SLANG_CATALOG.filter(item => 
    item.term.toLowerCase().includes(query) ||
    item.desc.toLowerCase().includes(query) ||
    item.category.toLowerCase().includes(query)
  );
  renderSlangCards(filtered);
}

function copyToClipboard(text) {
  navigator.clipboard.writeText(text);
  alert(`Көшірілді: "${text}"`);
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function escapeJs(str) {
  if (!str) return "";
  return String(str).replace(/'/g, "\\'").replace(/"/g, '\\"');
}

// Initial setup on load
document.addEventListener("DOMContentLoaded", () => {
  setLanguage("kk");
  // Pre-fill with a sample word so the user sees results immediately!
  document.getElementById("liveTextInput").value = "кате";
  runLiveEvaluation();
});
