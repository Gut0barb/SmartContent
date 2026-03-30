// ═══════════════════════════════════════════════════════════════════════════
// Verdi Content Orchestrator — Frontend Logic
// ═══════════════════════════════════════════════════════════════════════════

const specialistsCategories = {
    "Meio Ambiente": [
        { id: "gac-spec",     name: "GAC Specialist",   role: "Gerenciamento de Áreas" },
        { id: "gac-mgr",      name: "GAC Manager",      role: "Gestão de Passivos" },
        { id: "remediation",  name: "Remediation",      role: "Engenharia de Remediação" },
        { id: "hydro",        name: "Hydrogeology",     role: "Estudos de Água Subterrânea" },
        { id: "geology",      name: "Geology",          role: "Caracterização Geológica" },
        { id: "geophysics",   name: "Geophysics",       role: "Investigação Indireta" },
        { id: "fauna-flora",  name: "Fauna & Flora",    role: "Ecossistemas" },
        { id: "oceanographer",name: "Oceanographer",    role: "Dinâmica Costeira" },
        { id: "ecotox",       name: "Ecotoxicology",    role: "Avaliação de Risco" },
        { id: "microbio",     name: "Microbiology",     role: "Biorremediação" },
        { id: "esg-spec",     name: "ESG Specialist",   role: "Sustentabilidade" }
    ],
    "Saúde e Segurança (HSE)": [
        { id: "hse-mgr",      name: "HSE Manager",      role: "Segurança e Meio Ambiente" },
        { id: "occ-health",   name: "Occupational Health", role: "Saúde Ocupacional" },
        { id: "occ-safety",   name: "Occupational Safety", role: "Segurança do Trabalho" },
        { id: "ergonomics",   name: "Ergonomia",        role: "Análise Ergonômica" }
    ],
    "Comercial e Marketing": [
        { id: "comm-mgr",     name: "Commercial Manager",  role: "Gestão Comercial" },
        { id: "comm-analyst", name: "Commercial Analyst",  role: "Propostas Técnicas" },
        { id: "mkt-mgr",      name: "Marketing Manager",   role: "Gestão de Marca" },
        { id: "mkt-analyst",  name: "Marketing Analyst",   role: "Criação de Conteúdo" }
    ],
    "Educação e Projetos": [
        { id: "training",     name: "Training Dev",    role: "Educação Corporativa" },
        { id: "narrator",     name: "Video Narrator",  role: "Locução e Script" },
        { id: "pmo",          name: "PMO Specialist",  role: "Gestão de Portfólio" },
        { id: "proj-mgr",     name: "Project Manager", role: "PMO Operacional" }
    ],
    "Financeiro e Fiscal": [
        { id: "fin-analyst",  name: "Financial Analyst", role: "Controladoria" },
        { id: "fisc-analyst", name: "Fiscal Analyst",    role: "Tributário e Contratos" }
    ]
};

let selectedDesignBase  = "verdi_educacao";
let savedTeams          = JSON.parse(localStorage.getItem("verdiTeams")) || {};
let selectedBrandId     = null;
let selectedBrandRefs   = [];
let currentBrands       = [];

// ── Boot ───────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    initDropdown();
    initProductListeners();
    initDesignBaseSelector();
    initForm();
    initTeamPresets();
    initNav();
    initReviewModal();
    initViewerModal();
    initBrands();
});

// ═══════════════════════════════════════════════════════════════════════════
// DESIGN BASE SELECTOR
// ═══════════════════════════════════════════════════════════════════════════

function initDesignBaseSelector() {
    const radios = document.querySelectorAll("input[name='design_base']");
    radios.forEach(radio => {
        radio.addEventListener("change", () => {
            selectedDesignBase = radio.value;
            updateDesignBaseUI();
        });
    });
    updateDesignBaseUI();
}

function updateDesignBaseUI() {
    // Card highlight (dynamic cards)
    document.querySelectorAll(".design-base-card").forEach(card => {
        const radio = card.querySelector("input[type='radio']");
        card.classList.toggle("selected", radio && radio.checked);
    });

    // Sidebar indicator
    const dot   = document.getElementById("sidebarDesignDot");
    const label = document.getElementById("sidebarDesignLabel");
    
    const activeBrand = currentBrands.find(b => b.id === selectedBrandId);
    if (activeBrand) {
        dot.style.background = activeBrand.tokens?.primary || "#10b981";
        label.textContent = activeBrand.name;
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// SPECIALIST DROPDOWN
// ═══════════════════════════════════════════════════════════════════════════

function initDropdown() {
    const trigger = document.getElementById("specialistDropdownTrigger");
    const menu    = document.getElementById("specialistDropdownMenu");

    Object.keys(specialistsCategories).forEach(cat => {
        const catDiv = document.createElement("div");
        catDiv.className = "dropdown-category";
        catDiv.innerHTML = `<div class="cat-title">${cat}</div>`;

        specialistsCategories[cat].forEach(spec => {
            const item = document.createElement("label");
            item.className = "dropdown-item";
            item.innerHTML = `
                <input type="checkbox" value="${spec.id}" data-name="${spec.name}" data-role="${spec.role}">
                <div class="spec-info">
                    <strong>${spec.name}</strong>
                    <span>${spec.role}</span>
                </div>`;
            item.querySelector("input").addEventListener("change", e => handleSpecialistChange(e.target));
            catDiv.appendChild(item);
        });
        menu.appendChild(catDiv);
    });

    trigger.addEventListener("click", () => menu.classList.toggle("show"));

    // Close on outside click
    document.addEventListener("click", e => {
        if (!trigger.contains(e.target) && !menu.contains(e.target)) {
            menu.classList.remove("show");
        }
    });
}

function handleSpecialistChange(checkbox) {
    if (checkbox.checked) {
        if (!selectedSpecialists.find(s => s.id === checkbox.value)) {
            selectedSpecialists.push({ id: checkbox.value, name: checkbox.dataset.name, role: checkbox.dataset.role });
        }
    } else {
        selectedSpecialists = selectedSpecialists.filter(s => s.id !== checkbox.value);
    }
    updateSelectedSidebar();
}

function updateCheckboxesVisual() {
    document.querySelectorAll(".dropdown-item input[type='checkbox']").forEach(chk => {
        chk.checked = selectedSpecialists.some(s => s.id === chk.value);
    });
}

function updateSelectedSidebar() {
    const container = document.getElementById("selectedAgentsContainer");
    if (selectedSpecialists.length === 0) {
        container.innerHTML = '<p class="text-muted empty-selection">Nenhum especialista selecionado.</p>';
        return;
    }
    container.innerHTML = selectedSpecialists.map(spec => `
        <div class="specialist-item">
            <div class="avatar">${spec.name.substring(0, 2).toUpperCase()}</div>
            <div class="info">
                <p class="name">${spec.name}</p>
                <p class="role">${spec.role}</p>
            </div>
        </div>`).join("");
}

// ═══════════════════════════════════════════════════════════════════════════
// PRODUCT SELECTION & DYNAMIC FIELDS
// ═══════════════════════════════════════════════════════════════════════════

function initProductListeners() {
    document.querySelectorAll("input[name='product']").forEach(chk => {
        chk.addEventListener("change", () => {
            selectedProducts = Array.from(document.querySelectorAll("input[name='product']:checked")).map(i => i.value);
            renderDynamicFields();
        });
    });
}

function renderDynamicFields() {
    const container = document.getElementById("dynamicFields");
    container.innerHTML = "";

    if (selectedProducts.includes("artigos")) {
        container.innerHTML += `
            <div class="input-group full-width">
                <label>Comprimento do Artigo</label>
                <select id="dyn_article_length" style="padding:12px;background:#f1f5f9;border:1px solid var(--border);border-radius:8px;width:100%;">
                    <option value="curto">Curto (~500 palavras) — LinkedIn Pulse</option>
                    <option value="medio" selected>Médio (~1200 palavras) — Blog Técnico</option>
                    <option value="longo">Longo (+2500 palavras) — Artigo Científico / Whitepaper</option>
                </select>
            </div>`;
    }

    if (selectedProducts.includes("reels_roteiro")) {
        container.innerHTML += `
            <div class="input-group">
                <label>Quantidade de Reels</label>
                <input type="number" id="dyn_reels" value="3" min="1" max="6">
            </div>`;
    }

    if (selectedProducts.includes("carrossel_instagram")) {
        container.innerHTML += `
            <div class="input-group">
                <label>Slides do Carrossel</label>
                <input type="number" id="dyn_carousel_slides" value="10" min="5" max="20">
            </div>`;
    }

    if (selectedProducts.includes("post_instagram")) {
        container.innerHTML += `
            <div class="input-group">
                <label>Posts Instagram</label>
                <input type="number" id="dyn_posts_insta" value="2" min="1" max="5">
            </div>`;
    }

    if (selectedProducts.includes("post_linkedin")) {
        container.innerHTML += `
            <div class="input-group">
                <label>Posts LinkedIn</label>
                <input type="number" id="dyn_posts_linkedin" value="1" min="1" max="3">
            </div>`;
    }

    if (selectedProducts.includes("newsletter")) {
        container.innerHTML += `
            <div class="input-group full-width">
                <label>📧 Tópicos da Newsletter (até 4)</label>
                <p style="font-size:12px;color:var(--text-light);margin:0 0 10px 0;">Cada tópico gera uma seção completa com texto e imagem. Use temas que chamem para seus artigos, cursos ou palestras.</p>
                <input type="text" id="nl_topic_1" placeholder="Tópico 1 (obrigatório) — ex: Nova norma ABNT NBR 15495-2" style="margin-bottom:8px;">
                <input type="text" id="nl_topic_2" placeholder="Tópico 2 — ex: Inteligência Artificial no monitoramento ambiental" style="margin-bottom:8px;">
                <input type="text" id="nl_topic_3" placeholder="Tópico 3 — ex: Curso de GAC com 30h de conteúdo prático" style="margin-bottom:8px;">
                <input type="text" id="nl_topic_4" placeholder="Tópico 4 — ex: Palestra gratuita sobre ESG em Maio">
            </div>`;
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// FORM SUBMIT — starts orchestration
// ═══════════════════════════════════════════════════════════════════════════

function initForm() {
    document.getElementById("orchestratorForm").addEventListener("submit", e => {
        e.preventDefault();
        if (selectedSpecialists.length === 0) {
            alert("Selecione pelo menos um especialista na equipe.");
            return;
        }
        if (selectedProducts.length === 0) {
            alert("Selecione pelo menos um produto para ser gerado.");
            return;
        }
        startOrchestration();
    });
}

// ═══════════════════════════════════════════════════════════════════════════
// REVIEW MODAL
// ═══════════════════════════════════════════════════════════════════════════

function initReviewModal() {
    const modal    = document.getElementById("reviewModal");
    const btnClose = document.getElementById("closeReviewBtn");
    const btnOk    = document.getElementById("btnConfirmReview");

    btnClose && btnClose.addEventListener("click", () => closeModal(modal));
    btnOk    && btnOk.addEventListener("click", async () => {
        const customScript = document.getElementById("reviewScriptEditor").value;
        closeModal(modal);
        await continueOrchestration(customScript);
    });
}

function closeModal(modal) {
    modal.classList.remove("show");
    setTimeout(() => modal.classList.add("hidden"), 300);
}

// ═══════════════════════════════════════════════════════════════════════════
// ORCHESTRATION — Phase 1: draft script
// ═══════════════════════════════════════════════════════════════════════════

async function startOrchestration() {
    const timeline  = document.getElementById("timelineSection");
    const container = document.getElementById("automationStepsContainer");
    const progress  = document.getElementById("mainProgress");

    timeline.classList.remove("hidden");
    container.innerHTML = "";
    document.getElementById("resultsSection").classList.add("hidden");

    const steps = buildSteps();

    container.innerHTML = steps.map(s => `
        <div class="step" id="step-${s.id}">
            <div class="step-icon">${s.icon}</div>
            <div class="step-content">
                <h4>${s.title}</h4>
                <p>${s.desc}</p>
            </div>
            <div class="step-status">Aguardando</div>
        </div>`).join("");

    progress.style.width = "8%";
    setStepState("base", "active", "Elaborando rascunho...");

    const payload = buildPayload();

    try {
        const res = await fetch("http://localhost:8500/api/generate_script", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (!res.ok) { alert("Erro ao conectar com o backend FastAPI."); return; }

        const data = await res.json();

        setStepState("base", "done", "Rascunho Pronto ✓");
        progress.style.width = "18%";

        // Open review modal
        const modal  = document.getElementById("reviewModal");
        const editor = document.getElementById("reviewScriptEditor");
        editor.value = data.script;
        modal.classList.remove("hidden");
        modal.classList.add("show");

    } catch (err) {
        console.error(err);
        alert("Erro na requisição ao backend. Servidor está ligado?");
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// ORCHESTRATION — Phase 2: full generation
// ═══════════════════════════════════════════════════════════════════════════

async function continueOrchestration(customScript) {
    const progress = document.getElementById("mainProgress");
    const payload = {
        theme: document.getElementById("projScript").value,
        products: selectedProducts,
        specialists: selectedSpecialists,
        design_base: selectedDesignBase,
        brand_id: selectedBrandId,
        selected_refs: selectedBrandRefs,
        carousel_slides: parseInt(document.getElementById("dyn_carousel_slides")?.value || "10"),
        custom_script: customScript,
        newsletter_topics: [
            document.getElementById("nl_topic_1")?.value || "",
            document.getElementById("nl_topic_2")?.value || "",
            document.getElementById("nl_topic_3")?.value || "",
            document.getElementById("nl_topic_4")?.value || "",
        ].filter(t => t.trim() !== "")
    };

    // Remover animações fakes e usar progresso real do server
    progress.style.width = "5%";
    
    try {
        const res = await fetch("http://localhost:8500/api/orchestrate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (!res.ok) { alert("Erro no backend durante a orquestração."); return; }

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split("\n");
            buffer = lines.pop(); // Mantém o resto para o próximo chunk

            for (const line of lines) {
                if (!line.trim()) continue;
                try {
                    const event = JSON.parse(line);
                    
                    if (event.status === "progress") {
                        progress.style.width = `${event.progress}%`;
                        // Atualizar status visual se o step mapear
                        if (event.progress >= 15) setStepState("notebooklm", "done", "Concluído ✓");
                        if (event.progress >= 20) setStepState("youtube", "done", "Concluído ✓");
                        if (event.progress >= 30) setStepState("reels", "done", "Concluído ✓");
                        if (event.progress >= 75) setStepState("carousel", "done", "Concluído ✓");
                        if (event.progress >= 80) setStepState("post_insta", "done", "Concluído ✓");
                        if (event.progress >= 85) setStepState("post_linkedin", "done", "Concluído ✓");
                        if (event.progress >= 93) setStepState("newsletter", "done", "Concluído ✓");
                    }

                    if (event.status === "completed") {
                        progress.style.width = "100%";
                        setStepState("review", "done", "Pronto para Download!");
                        
                        const data = event;
                        // ── ZIP download button ────────────────────────────────────
                        const zipBlob = b64toBlob(data.zip_base64, "application/zip");
                        const zipUrl  = URL.createObjectURL(zipBlob);
                        const btnZip  = document.getElementById("downloadZipBtn");
                        btnZip.href     = zipUrl;
                        btnZip.download = `verdi_conteudo_${Date.now()}.zip`;

                        // ── Individual file download buttons ──────────────────────
                        const files = data.files || {};
                        injectDownloadBtn("base",      "gemini_raw_output.md",        files["gemini_raw_output.md"]);
                        injectDownloadBtn("notebooklm","notebooklm_dashboard.html",   files["notebooklm_dashboard.html"], "text/html");
                        injectDownloadBtn("youtube",   "youtube_metadata.md",         files["youtube_metadata.md"]);
                        
                        injectDownloadBtn("reels",     "reels_instagram.md",          files["reels_instagram.md"]);
                        Object.keys(files).forEach(f => {
                            if (f.startsWith("imagens_reels/")) {
                                const name = f.split("/").pop();
                                injectDownloadBtn("reels", name, files[f]);
                            }
                        });

                        injectDownloadBtn("carousel",  "carrossel_instagram.md",      files["carrossel_instagram.md"]);
                        Object.keys(files).forEach(f => {
                            if (f.startsWith("imagens_carrossel/")) {
                                const name = f.split("/").pop();
                                injectDownloadBtn("carousel", name, files[f]);
                            }
                        });

                        injectDownloadBtn("post_insta", "posts_instagram.md",         files["posts_instagram.md"]);
                        Object.keys(files).forEach(f => {
                            if (f.startsWith("posts_instagram/")) {
                                const name = f.split("/").pop();
                                injectDownloadBtn("post_insta", name, files[f]);
                            }
                        });

                        injectDownloadBtn("post_linkedin", "posts_linkedin.md",       files["posts_linkedin.md"]);
                        Object.keys(files).forEach(f => {
                            if (f.startsWith("posts_linkedin/")) {
                                const name = f.split("/").pop();
                                injectDownloadBtn("post_linkedin", name, files[f]);
                            }
                        });

                        injectDownloadBtn("newsletter", "newsletter.html", files["newsletter.html"], "text/html");

                        document.getElementById("resultsSection").classList.remove("hidden");
                    }

                    if (event.status === "error") {
                        alert("Erro na orquestração: " + event.message);
                    }

                } catch (e) { console.error("Erro ao processar linha do stream:", e); }
            }
        }

    } catch (err) {
        console.error(err);
        alert("Erro de conexão com o servidor backend.");
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// Helpers
// ═══════════════════════════════════════════════════════════════════════════

function buildPayload() {
    return {
        specialists:     selectedSpecialists,
        products:        selectedProducts,
        theme:           document.getElementById("projScript").value || "Tema Geral",
        design_base:     selectedDesignBase,
        brand_id:        selectedBrandId,
        selected_refs:   selectedBrandRefs,
        reels_count:     parseInt(document.getElementById("dyn_reels")?.value || "3"),
        article_length:  document.getElementById("dyn_article_length")?.value || "medio",
        carousel_slides: parseInt(document.getElementById("dyn_carousel_slides")?.value || "10"),
        posts_insta_count: parseInt(document.getElementById("dyn_posts_insta")?.value || "2"),
        posts_linkedin_count: parseInt(document.getElementById("dyn_posts_linkedin")?.value || "1"),
        custom_instructions: document.getElementById("customInstructions")?.value || "",
        newsletter_topics: [
            document.getElementById("nl_topic_1")?.value || "",
            document.getElementById("nl_topic_2")?.value || "",
            document.getElementById("nl_topic_3")?.value || "",
            document.getElementById("nl_topic_4")?.value || "",
        ].filter(t => t.trim() !== "")
    };
}

function buildSteps() {
    const steps = [
        { id: "base", icon: "📝", title: "Geração de Conteúdo (Rascunho)", desc: `${selectedSpecialists.length} especialistas Verdi colaborando.` }
    ];

    if (selectedProducts.includes("artigos") ||
        selectedProducts.includes("reels_roteiro") ||
        selectedProducts.includes("carrossel_instagram") ||
        selectedProducts.includes("video_aula")) {
        steps.push({ id: "notebooklm", icon: "📚", title: "NotebookLM — Dashboard Visual", desc: "Mapas mentais, guia de estudos e imagem de capa." });
    }

    if (selectedProducts.includes("youtube_metadata")) {
        steps.push({ id: "youtube", icon: "▶️", title: "SEO YouTube (Método Joba)", desc: "Títulos, descrição premium e tags avançadas." });
    }

    if (selectedProducts.includes("reels_roteiro")) {
        steps.push({ id: "reels", icon: "📱", title: "Reels Instagram", desc: "Roteiros completos + geração de imagens via NanoBanana." });
    }

    if (selectedProducts.includes("carrossel_instagram")) {
        steps.push({ id: "carousel", icon: "🃏", title: "Carrossel Instagram", desc: "10 slides estruturados + 10 imagens premium (Gemini Imagen)." });
    }

    if (selectedProducts.includes("post_instagram")) {
        steps.push({ id: "post_insta", icon: "📸", title: "Social Post (Instagram)", desc: "Criação de legendas + imagens profissionais." });
    }

    if (selectedProducts.includes("post_linkedin")) {
        steps.push({ id: "post_linkedin", icon: "💼", title: "Social Post (LinkedIn)", desc: "Postagens corporativas + visual técnico." });
    }

    if (selectedProducts.includes("newsletter")) {
        steps.push({ id: "newsletter", icon: "📧", title: "Newsletter HTML", desc: "Conteúdo editorial + imagens embutidas, pronta para disparar." });
    }

    steps.push({ id: "review", icon: "📦", title: "Empacotamento Final ZIP", desc: "Todos os arquivos compactados e prontos para download." });

    return steps;
}

function setStepState(id, state, statusText) {
    const el = document.getElementById(`step-${id}`);
    if (!el) return;
    el.classList.remove("active", "done");
    if (state) el.classList.add(state);
    el.querySelector(".step-status").innerText = statusText;
}

function injectDownloadBtn(stepId, filename, content, type = "text/plain") {
    if (!content) return;
    const stepEl = document.getElementById(`step-${stepId}`);
    if (!stepEl) return;

    let url;
    // Se o conteúdo parecer ser Base64 ou o arquivo for imagem, tratamos como binário
    if (filename.match(/\.(png|jpg|jpeg|gif|zip)$/i) || (typeof content === 'string' && content.length > 500 && !content.includes('\n'))) {
        const mime = filename.endsWith('.zip') ? 'application/zip' : 'image/png';
        const blob = b64toBlob(content, mime);
        url = URL.createObjectURL(blob);
    } else {
        const blob = new Blob([content], { type });
        url = URL.createObjectURL(blob);
    }

    const a    = document.createElement("a");
    a.href      = url;
    a.download  = filename;
    a.className = "btn-step-download";
    a.innerHTML = `⬇️ ${filename}`;
    stepEl.querySelector(".step-content").appendChild(a);
}

function b64toBlob(b64Data, contentType = "", sliceSize = 512) {
    const byteChars   = atob(b64Data);
    const byteArrays  = [];
    for (let offset = 0; offset < byteChars.length; offset += sliceSize) {
        const slice  = byteChars.slice(offset, offset + sliceSize);
        const bytes  = new Uint8Array(slice.length);
        for (let i = 0; i < slice.length; i++) bytes[i] = slice.charCodeAt(i);
        byteArrays.push(bytes);
    }
    return new Blob(byteArrays, { type: contentType });
}

// ═══════════════════════════════════════════════════════════════════════════
// TEAM PRESETS & MAGIC SUGGESTION
// ═══════════════════════════════════════════════════════════════════════════

function initTeamPresets() {
    updateTeamsDropdown();

    document.getElementById("btnSaveTeam").addEventListener("click", () => {
        if (selectedSpecialists.length === 0) {
            alert("Selecione pelo menos um especialista para salvar um time.");
            return;
        }
        const name = prompt("Nome deste Time de Especialistas:");
        if (name) {
            savedTeams[name] = selectedSpecialists.map(s => s.id);
            localStorage.setItem("verdiTeams", JSON.stringify(savedTeams));
            updateTeamsDropdown();
            alert("Time salvo com sucesso!");
        }
    });

    document.getElementById("savedTeamsDropdown").addEventListener("change", e => {
        const name = e.target.value;
        if (!name) return;
        const ids = savedTeams[name];
        if (!ids) return;

        selectedSpecialists = [];
        Object.values(specialistsCategories).forEach(arr =>
            arr.forEach(spec => { if (ids.includes(spec.id)) selectedSpecialists.push(spec); })
        );
        updateCheckboxesVisual();
        updateSelectedSidebar();
    });

    document.getElementById("btnSuggestTeam").addEventListener("click", () => {
        const text = document.getElementById("projScript").value.toLowerCase();
        if (!text.trim()) {
            alert("Descreva o tema para sugerir a equipe.");
            return;
        }

        const suggested = new Set();

        const rules = [
            // Meio Ambiente, GAC e Sustentabilidade
            [["contamina", "gac", "amostragem", "passivo", "cetesb", "conama", "avaliação preliminar", "investigação"] , ["gac-spec", "gac-mgr"]],
            [["água", "fluxo", "bombeamento", "aqüífero", "hidrogeologia", "lençol freático", "hidráulica", "pluma"]   , ["hydro"]],
            [["geologia", "solo", "litologia", "estratigrafia", "perfilagem", "rocha", "pedologia"]                    , ["geology"]],
            [["sondagem", "radar", "gpr", "geofísica", "eletrorresistividade", "tomografia", "magnetometria"]         , ["geophysics"]],
            [["remediação", "isco", "extração", "své", "mpe", "oxidação", "in situ", "barreira", "tratamento"]         , ["remediation"]],
            [["animais", "flora", "biodiversidade", "fauna", "vegetaç", "licenciamento", "eia", "rima", "app"]        , ["fauna-flora"]],
            [["oceano", "mar", "costeira", "marítimo", "onda", "batimetria", "hidrodinâmica"]                         , ["oceanographer"]],
            [["ecotox", "risco toxicológico", "toxicidade", "exposição"]                                              , ["ecotox"]],
            [["microbiologia", "bactéria", "biorremediação", "microrganismo", "biopilha", "atenuação"]                , ["microbio"]],
            [["esg", "governança", "sustentabilidade", "sustentável", "carbono", "mudanças climáticas", "descarbonização", "social"]      , ["esg-spec"]],
            
            // Educação e Projetos
            [["treinamento", "curso", "educação", "capacitação", "aula", "didática", "aprendizado", "workshop"]        , ["training"]],
            [["vídeo", "locução", "roteiro visual", "narrador", "youtube"]                                            , ["narrator"]],
            [["pmo", "cronograma", "gestão", "projeto", "escopo", "prazo", "entregáveis"]                             , ["pmo", "proj-mgr"]],
            
            // Comercial e Marketing
            [["marketing", "instagram", "redes", "conteúdo", "reel", "carrossel", "linkedin", "post", "copy", "seo"]   , ["mkt-analyst", "mkt-mgr"]],
            [["comercial", "proposta", "negociação", "cliente", "venda", "orçamento"]                                 , ["comm-mgr", "comm-analyst"]],

            // Saúde e Segurança (HSE)
            [["segurança", "nr", "epi", "acidente", "risco ocupacional", "sst", "apr", "incidente", "prevenção"]       , ["occ-safety", "hse-mgr"]],
            [["saúde", "pcmso", "médico", "ocupacional", "doença", "aso", "trabalho"]                                  , ["occ-health"]],
            [["ergonomia", "postura", "esforço", "ler", "dort"]                                                       , ["ergonomics"]],
            
            // Financeiro e Fiscal
            [["financeir", "custos", "capex", "opex", "roi", "viabilidade"]                                           , ["fin-analyst"]],
            [["fiscal", "tributário", "imposto", "contrato", "jurídico"]                                              , ["fisc-analyst"]]
        ];

        rules.forEach(([keywords, ids]) => {
            if (keywords.some(kw => text.includes(kw))) ids.forEach(id => suggested.add(id));
        });

        if (suggested.size === 0) {
            suggested.add("proj-mgr");
            suggested.add("mkt-analyst");
            alert("Nenhuma keyword específica detectada. Sugerindo PMO e Marketing Analyst.");
        } else {
            alert(`${suggested.size} especialistas identificados com base nos tópicos mencionados.`);
        }

        selectedSpecialists = [];
        Object.values(specialistsCategories).forEach(arr =>
            arr.forEach(spec => { if (suggested.has(spec.id)) selectedSpecialists.push(spec); })
        );
        updateCheckboxesVisual();
        updateSelectedSidebar();
    });
}

function updateTeamsDropdown() {
    const dd = document.getElementById("savedTeamsDropdown");
    dd.innerHTML = '<option value="">Carregar Time Salvo...</option>';
    Object.keys(savedTeams).forEach(name => {
        const opt    = document.createElement("option");
        opt.value    = name;
        opt.innerText = name;
        dd.appendChild(opt);
    });
}

// ═══════════════════════════════════════════════════════════════════════════
// NAVIGATION (SPA)
// ═══════════════════════════════════════════════════════════════════════════

function initNav() {
    const btnDash   = document.getElementById("navDashboard");
    const btnBrands = document.getElementById("navBrands");
    const btnRepo   = document.getElementById("navRepository");

    btnDash.addEventListener("click", () => switchView("viewDashboard"));
    btnBrands.addEventListener("click", () => {
        switchView("viewBrands");
        loadBrands();
    });
    btnRepo.addEventListener("click", () => {
        switchView("viewRepository");
        loadHistory();
    });
}

function switchView(viewId) {
    // Hide all views
    document.querySelectorAll(".spa-view").forEach(v => v.classList.add("hidden"));
    // Deactivate all nav buttons
    document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));

    // Show target view
    const targetView = document.getElementById(viewId);
    if (targetView) targetView.classList.remove("hidden");

    // Activate target nav button
    if (viewId === "viewDashboard")  document.getElementById("navDashboard").classList.add("active");
    if (viewId === "viewBrands")     document.getElementById("navBrands").classList.add("active");
    if (viewId === "viewRepository") document.getElementById("navRepository").classList.add("active");
}

// ═══════════════════════════════════════════════════════════════════════════
// BRANDS MANAGEMENT
// ═══════════════════════════════════════════════════════════════════════════

function initBrands() {
    document.getElementById("btnNewBrand").addEventListener("click", () => openBrandEditor(null));
    document.getElementById("brandForm").addEventListener("submit", handleBrandSubmit);
    document.getElementById("btnDeleteBrand").addEventListener("click", handleBrandDelete);
    
    // Uploads
    document.getElementById("logoFile").addEventListener("change", (e) => handleFileUpload(e, "logo"));
    document.getElementById("refFile").addEventListener("change", (e) => handleFileUpload(e, "reference"));

    // Brand Selector
    const selector = document.getElementById("brandSelector");
    selector.addEventListener("change", () => {
        selectedBrandId = selector.value;
        updateRefSelectionUI();
    });

    loadBrands();
}

async function loadBrands() {
    try {
        const res = await fetch("http://localhost:8500/api/brands");
        currentBrands = await res.json();
        renderBrandsList();
        renderBrandCards(); // Nova função
        updateBrandSelector();
    } catch (e) { console.error("Erro marcas:", e); }
}

function renderBrandCards() {
    const container = document.getElementById("brandCardsContainer");
    if (!container) return;
    container.innerHTML = "";

    currentBrands.forEach(b => {
        const label = document.createElement("label");
        label.className = "design-base-card";
        label.innerHTML = `
            <input type="radio" name="design_base_dynamic" value="${b.id}" ${selectedBrandId === b.id ? 'checked' : ''}>
            <div class="design-card-inner">
                <div class="design-palette">
                    <span class="swatch" style="background:${b.tokens?.primary || '#ccc'}"></span>
                    <span class="swatch" style="background:${b.tokens?.secondary || '#eee'}"></span>
                </div>
                <div class="design-card-text">
                    <strong>${b.name}</strong>
                    <span>${(b.visual_description || '').substring(0, 40)}...</span>
                </div>
            </div>
        `;

        label.querySelector("input").addEventListener("change", (e) => {
            selectedBrandId = e.target.value;
            // Sincronizar com o dropdown
            document.getElementById("brandSelector").value = selectedBrandId;
            updateRefSelectionUI();
            updateDesignBaseUI(); // Highlight do card
        });

        container.appendChild(label);
    });
}

function renderBrandsList() {
    const container = document.getElementById("brandsList");
    container.innerHTML = "";
    currentBrands.forEach(b => {
        const div = document.createElement("div");
        div.className = "brand-card-mini";
        div.onclick = () => openBrandEditor(b);
        div.innerHTML = `
            <div class="brand-mini-palette">
                <span class="mini-swatch" style="background:${b.tokens?.primary || '#ccc'}"></span>
                <span class="mini-swatch" style="background:${b.tokens?.secondary || '#eee'}"></span>
            </div>
            <div class="brand-mini-info">
                <strong>${b.name || 'Nova Empresa'}</strong>
                <span>${(b.visual_description || '').substring(0, 30)}...</span>
            </div>
        `;
        container.appendChild(div);
    });
}

function updateBrandSelector() {
    const selector = document.getElementById("brandSelector");
    const dynamicGroup = selector.querySelector("optgroup[label='Minhas Empresas']");
    if (dynamicGroup) dynamicGroup.remove();
    
    const newGroup = document.createElement("optgroup");
    newGroup.label = "Minhas Empresas";
    currentBrands.forEach(b => {
        const opt = document.createElement("option");
        opt.value = b.id;
        opt.textContent = b.name;
        newGroup.appendChild(opt);
    });
    selector.appendChild(newGroup);
}

function openBrandEditor(brand) {
    const editor = document.getElementById("brandEditor");
    editor.classList.remove("hidden");
    const title = document.getElementById("brandEditorTitle");
    const idField = document.getElementById("editBrandId");

    if (brand) {
        title.textContent = `Editar: ${brand.name}`;
        idField.value = brand.id;
        document.getElementById("brandName").value = brand.name;
        document.getElementById("brandColorPrimary").value = brand.tokens?.primary || "#2E7D32";
        document.getElementById("brandColorSecondary").value = brand.tokens?.secondary || "#F57F17";
        document.getElementById("brandVisualCtx").value = brand.visual_description || "";
        renderAssetPreviews(brand);
        document.getElementById("btnDeleteBrand").classList.remove("hidden");
    } else {
        title.textContent = "Nova Empresa";
        document.getElementById("brandForm").reset();
        idField.value = "";
        document.getElementById("refFilesList").innerHTML = "";
        document.getElementById("btnDeleteBrand").classList.add("hidden");
    }
}

async function handleBrandSubmit(e) {
    e.preventDefault();
    const id = document.getElementById("editBrandId").value;
    const existing = currentBrands.find(b => b.id === id);
    const brandData = {
        id: id || null,
        name: document.getElementById("brandName").value,
        tokens: {
            primary: document.getElementById("brandColorPrimary").value,
            secondary: document.getElementById("brandColorSecondary").value
        },
        visual_description: document.getElementById("brandVisualCtx").value,
        assets: existing ? existing.assets : []
    };

    try {
        await fetch("http://localhost:8500/api/brands", {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify(brandData)
        });
        loadBrands();
        alert("Salvo!");
    } catch (e) { alert("Erro ao salvar."); }
}

async function handleBrandDelete() {
    const id = document.getElementById("editBrandId").value;
    if (!id || !confirm("Excluir?")) return;
    try {
        await fetch(`http://localhost:8500/api/brands/${id}`, { method: "DELETE" });
        document.getElementById("brandEditor").classList.add("hidden");
        loadBrands();
    } catch (e) { alert("Erro."); }
}

async function handleFileUpload(e, type) {
    const brandIdField = document.getElementById("editBrandId");
    const brandId = brandIdField.value;
    if (!brandId) { alert("Salve a marca primeiro."); return; }
    
    // Obter o estado MAIS RECENTE da marca do array central
    const brand = currentBrands.find(b => b.id === brandId);
    if (!brand) return;

    const file = e.target.files[0];
    if (!file) return;

    const fd = new FormData();
    fd.append("file", file);
    try {
        const res = await fetch(`http://localhost:8500/api/brands/${brandId}/upload`, { method: "POST", body: fd });
        const result = await res.json();
        
        // CUMULATIVO: Garantir que adicionamos ao array existente
        brand.assets = brand.assets || [];
        brand.assets.push({ filename: result.filename, type });
        
        // Persistir o objeto COMPLETO da marca (com todos os assets anteriores + o novo)
        await fetch("http://localhost:8500/api/brands", {
            method: "POST", headers: { "Content-Type": "application/json" }, 
            body: JSON.stringify(brand)
        });
        
        // Recarregar globalmente as marcas do server para garantir sincronia
        await loadBrands(); 
        
        // Re-renderizar o editor para a marca atual com a lista atualizada
        const updatedBrand = currentBrands.find(b => b.id === brandId);
        renderAssetPreviews(updatedBrand);
        
        // Se for uma referência, atualizar também a UI de seleção do dashboard
        if (type === "reference") updateRefSelectionUI();

    } catch (err) { console.error("Erro upload:", err); alert("Erro ao fazer upload."); }
}

function renderAssetPreviews(brand) {
    const container = document.getElementById("refFilesList");
    container.innerHTML = "";
    (brand.assets || []).forEach(asset => {
        const div = document.createElement("div");
        div.className = "asset-preview-item";
        div.innerHTML = `
            <img src="http://localhost:8500/api/brands/${brand.id}/assets/${asset.filename}" title="${asset.filename}">
            <button class="btn-delete-asset" onclick="handleAssetDelete('${brand.id}', '${asset.filename}')" title="Excluir arquivo">×</button>
        `;
        container.appendChild(div);
    });
}

async function handleAssetDelete(brandId, filename) {
    if (!confirm(`Excluir o arquivo ${filename}?`)) return;
    
    try {
        const res = await fetch(`http://localhost:8500/api/brands/${brandId}/assets/${filename}`, {
            method: "DELETE"
        });
        
        if (res.ok) {
            // Recarregar globalmente
            await loadBrands();
            
            // Re-renderizar o editor para a marca atual
            const updatedBrand = currentBrands.find(b => b.id === brandId);
            if (updatedBrand) {
                renderAssetPreviews(updatedBrand);
                updateRefSelectionUI();
            }
        }
    } catch (err) {
        console.error("Erro ao deletar asset:", err);
        alert("Erro ao deletar arquivo.");
    }
}

function updateRefSelectionUI() {
    const group = document.getElementById("refSelectionGroup");
    const container = document.getElementById("refChipsContainer");
    container.innerHTML = "";
    selectedBrandRefs = [];
    const brand = currentBrands.find(b => b.id === selectedBrandId);
    if (!brand || !brand.assets || brand.assets.length === 0) {
        group.classList.add("hidden"); return;
    }
    group.classList.remove("hidden");
    brand.assets.forEach(asset => {
        if (asset.type !== "reference") return;
        const chip = document.createElement("div");
        chip.className = "ref-chip";
        chip.innerHTML = `<img src="http://localhost:8500/api/brands/${brand.id}/assets/${asset.filename}"><span>${asset.filename}</span>`;
        chip.onclick = () => {
            chip.classList.toggle("active");
            if (chip.classList.contains("active")) selectedBrandRefs.push(asset.filename);
            else selectedBrandRefs = selectedBrandRefs.filter(r => r !== asset.filename);
        };
        container.appendChild(chip);
    });
}

// ═══════════════════════════════════════════════════════════════════════════
// FILE VIEWER MODAL
// ═══════════════════════════════════════════════════════════════════════════

let currentGenId = null;

function initViewerModal() {
    const modal   = document.getElementById("fileViewerModal");
    const btnClose = document.getElementById("closeViewerBtn");
    btnClose.addEventListener("click", () => {
        closeModal(modal);
        document.getElementById("viewerContent").innerText = "";
        currentGenId = null;
    });
}

// ═══════════════════════════════════════════════════════════════════════════
// REPOSITORY / HISTORY
// ═══════════════════════════════════════════════════════════════════════════

const PRODUCT_LABELS = {
    artigos:              "📝 Artigo",
    reels_roteiro:        "📱 Reels",
    carrossel_instagram:  "🃏 Carrossel",
    youtube_metadata:     "▶️ SEO YouTube",
    // legacy labels
    video_aula:           "🎓 Vídeo Aula",
    reels:                "📱 Reels",
};

const DESIGN_LABELS = {
    verdi_educacao:     "🌿 Verdi Educação",
    inteligencia_verdi: "🔷 Inteligência Verdi",
};

async function loadHistory() {
    const list = document.getElementById("repositoryList");
    list.innerHTML = '<p class="text-muted text-center" style="margin-top:2rem;">Carregando repositório...</p>';

    try {
        const res  = await fetch("http://localhost:8500/api/history");
        if (!res.ok) throw new Error("Failed to load history");
        const data = await res.json();

        if (data.length === 0) {
            list.innerHTML = '<p class="text-muted text-center" style="margin-top:2rem;">Nenhuma geração salva.</p>';
            return;
        }

        list.innerHTML = data.map(item => {
            const productTags = (item.products || [])
                .map(p => `<span class="product-tag">${PRODUCT_LABELS[p] || p}</span>`)
                .join("");
            const designLabel = DESIGN_LABELS[item.design_base] || "";
            return `
            <div class="history-item" id="historico-${item.id}">
                <div class="history-info">
                    <h4>${item.theme}</h4>
                    <p class="history-meta">
                        📅 ${item.date}
                        ${designLabel ? ` &nbsp;|&nbsp; ${designLabel}` : ""}
                    </p>
                    <div class="product-tags">${productTags}</div>
                </div>
                <div class="actions-group">
                    <button class="btn-view" onclick="openFileViewer('${item.id}', '${item.theme.replace(/'/g, "\\'")}')">👁️ Visor Online</button>
                    <a href="http://localhost:8500/api/history/${item.id}/download" class="btn-step-download" download>📥 Baixar ZIP</a>
                    <button class="btn-danger" onclick="deleteHistory('${item.id}')">🗑️ Apagar</button>
                </div>
            </div>`;
        }).join("");

    } catch (err) {
        list.innerHTML = '<p class="text-muted text-center" style="color:var(--danger);margin-top:2rem;">Erro ao carregar o repositório.</p>';
        console.error(err);
    }
}

async function deleteHistory(genId) {
    if (!confirm("Excluir definitivamente este pacote do servidor?")) return;
    try {
        const res = await fetch(`http://localhost:8500/api/history/${genId}`, { method: "DELETE" });
        if (res.ok) {
            document.getElementById(`historico-${genId}`)?.remove();
            if (!document.querySelector(".history-item")) {
                document.getElementById("repositoryList").innerHTML =
                    '<p class="text-muted text-center" style="margin-top:2rem;">Nenhuma geração salva.</p>';
            }
        } else {
            alert("Erro ao excluir do servidor.");
        }
    } catch {
        alert("Falha de conexão.");
    }
}

async function openFileViewer(genId, themeName) {
    currentGenId = genId;
    const modal    = document.getElementById("fileViewerModal");
    const title    = document.getElementById("viewerTitle");
    const fileList = document.getElementById("viewerFileList");
    const content  = document.getElementById("viewerContent");
    const loader   = document.getElementById("viewerLoading");

    title.innerText   = "📁 " + themeName;
    fileList.innerHTML = '<p style="font-size:0.8rem;color:var(--text-dim);">Buscando arquivos...</p>';
    content.innerText  = "";
    modal.classList.remove("hidden");
    modal.classList.add("show");

    try {
        const res  = await fetch(`http://localhost:8500/api/history/${genId}/files`);
        const data = await res.json();

        fileList.innerHTML = "";
        data.files.forEach(file => {
            const li = document.createElement("li");
            li.className = "file-list-item";
            li.innerHTML  = "📄 " + file;
            li.onclick    = async () => {
                document.querySelectorAll(".file-list-item").forEach(el => el.classList.remove("active"));
                li.classList.add("active");
                content.innerText = "";
                loader.classList.remove("hidden");
                try {
                    const fr  = await fetch(`http://localhost:8500/api/history/${genId}/file/${encodeURIComponent(file)}`);
                    const fd  = await fr.json();
                    if (file.endsWith(".html")) {
                        content.innerHTML = `<iframe srcdoc="${fd.content.replace(/"/g, "&quot;")}" style="width:100%;height:50vh;border:none;border-radius:8px;background:white;"></iframe>`;
                    } else {
                        content.innerText = fd.content;
                    }
                } catch {
                    content.innerText = "Falha ao ler o arquivo.";
                } finally {
                    loader.classList.add("hidden");
                }
            };
            fileList.appendChild(li);
        });

    } catch {
        fileList.innerHTML = '<p style="color:var(--danger);">Erro ao listar arquivos!</p>';
    }
}
