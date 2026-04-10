/**
 * 商业化槽位
 * - 总开关与各槽位由 GET /api/v1/monetization/slots 下发
 * - 支持主视觉图 image_url（https 或 /static/…）与可选跳转 link_url
 * - 不接第三方广告脚本；enforceNoDeliveryInPhase1 仍会移除常见广告外链脚本
 */
(function () {
    function escapeHtml(text) {
        return String(text ?? "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;");
    }

    function escapeAttr(text) {
        return String(text ?? "")
            .replace(/&/g, "&amp;")
            .replace(/"/g, "&quot;")
            .replace(/</g, "&lt;")
            .replace(/\n/g, " ");
    }

    /** 与后端 monetization_schema 白名单一致 */
    function isAllowedMonetizationUrl(url) {
        if (!url || typeof url !== "string") return false;
        const v = url.trim();
        if (!v || v.length > 1024) return false;
        if (v.startsWith("/static/")) {
            if (v.includes("..")) return false;
            return /^\/static\/[\w\-./?#=&%~+]+$/i.test(v);
        }
        try {
            const u = new URL(v);
            if (u.protocol === "https:") return true;
            if (u.protocol === "http:") {
                const h = (u.hostname || "").toLowerCase();
                return h === "localhost" || h === "127.0.0.1";
            }
            return false;
        } catch (_) {
            return false;
        }
    }

    const DEFAULT_CONFIG = {
        enabled: false,
        slots: {
            home_top_banner: {
                enabled: false,
                label: "示例·横幅",
                image_url: "",
                link_url: "",
                placeholder_text:
                    "【示例】首页顶部横幅位：通栏展示位，适合品牌横幅或活动头图；正式投放可换图或自定义 HTML。",
            },
            home_feed_inline_1: {
                enabled: false,
                label: "示例·信息流",
                image_url: "",
                link_url: "",
                placeholder_text: "【示例】首页信息流插入位：位于「新内容」列表上方，适合原生图文推广或专题入口。",
            },
            article_inline_mid: {
                enabled: false,
                label: "示例·文中",
                image_url: "",
                link_url: "",
                placeholder_text:
                    "【示例】文章页中段：位于正文与「写阅读笔记」之间，适合相关阅读、赞助说明或轻量推广。",
            },
            author_top_banner: {
                enabled: false,
                label: "示例·作者页",
                image_url: "",
                link_url: "",
                placeholder_text: "【示例】作者页顶部：位于作者名与简介之上，适合作者合作、专栏赞助或品牌露出。",
            },
        },
    };
    let SLOT_CONFIG = JSON.parse(JSON.stringify(DEFAULT_CONFIG));
    const SLOT_RULES = {
        home_top_banner: { forbiddenSelectors: [".post-content"] },
        home_feed_inline_1: { forbiddenSelectors: [".post-content"] },
        article_inline_mid: { forbiddenSelectors: [".post-content p:first-child", ".post-content h1:first-child"] },
        author_top_banner: { forbiddenSelectors: [".post-content"] },
    };

    async function loadConfig() {
        try {
            const res = await fetch("/api/v1/monetization/slots");
            const result = await res.json();
            if (!res.ok || !result || typeof result !== "object") return;
            const remote = result.data || {};
            const slots = {};
            Object.keys(DEFAULT_CONFIG.slots).forEach((key) => {
                const base = { ...DEFAULT_CONFIG.slots[key] };
                const patch = (remote.slots || {})[key];
                slots[key] = patch && typeof patch === "object" ? { ...base, ...patch } : base;
            });
            SLOT_CONFIG = {
                enabled: !!remote.enabled,
                slots,
            };
        } catch (_) {}
    }

    function renderSlot(slotId) {
        const container = document.querySelector(`[data-ad-slot="${slotId}"]`);
        if (!container) return;
        const slot = SLOT_CONFIG.slots[slotId];
        const rules = SLOT_RULES[slotId] || { forbiddenSelectors: [] };
        const isForbiddenArea = (rules.forbiddenSelectors || []).some((selector) => {
            try {
                return container.closest(selector) !== null;
            } catch (_) {
                return false;
            }
        });
        if (!SLOT_CONFIG.enabled || !slot || !slot.enabled) {
            container.style.display = "none";
            container.innerHTML = "";
            return;
        }
        if (isForbiddenArea) {
            container.style.display = "none";
            container.innerHTML = "";
            return;
        }
        container.style.display = "block";
        const textTrim = (slot.placeholder_text && String(slot.placeholder_text).trim()) || "";
        const imgRaw = slot.image_url && String(slot.image_url).trim();
        const linkRaw = slot.link_url && String(slot.link_url).trim();
        const imgOk = imgRaw && isAllowedMonetizationUrl(imgRaw);
        const linkOk = linkRaw && isAllowedMonetizationUrl(linkRaw);

        const safeLabel = escapeHtml(slot.label || "广告");
        const safeKey = escapeHtml(slotId);
        const fallbackLine = `${slot.label || "广告"}位：${slotId}`;

        let mediaBlock = "";
        if (imgOk) {
            const src = escapeAttr(imgRaw);
            const imgTag = `<img class="nbs-commercial-slot__img" src="${src}" alt="${safeLabel}" loading="lazy" decoding="async">`;
            if (linkOk) {
                const href = escapeAttr(linkRaw);
                mediaBlock = `<div class="nbs-commercial-slot__media"><a class="nbs-commercial-slot__imglink" href="${href}" target="_blank" rel="nofollow sponsored noopener">${imgTag}</a></div>`;
            } else {
                mediaBlock = `<div class="nbs-commercial-slot__media">${imgTag}</div>`;
            }
        }

        let textBlock = "";
        if (imgOk) {
            if (textTrim) {
                textBlock = `<div class="nbs-commercial-slot__content">${escapeHtml(textTrim)}</div>`;
            }
        } else if (linkOk) {
            const href = escapeAttr(linkRaw);
            const linkText = textTrim || "了解更多";
            textBlock = `<div class="nbs-commercial-slot__content"><a href="${href}" target="_blank" rel="nofollow sponsored noopener">${escapeHtml(linkText)}</a></div>`;
        } else {
            textBlock = `<div class="nbs-commercial-slot__content">${escapeHtml(textTrim || fallbackLine)}</div>`;
        }

        container.innerHTML = `
            <aside class="nbs-commercial-slot" data-slot-key="${safeKey}">
                <div class="nbs-commercial-slot__meta">
                    <span class="nbs-commercial-slot__badge">${safeLabel}</span>
                </div>
                ${mediaBlock}
                ${textBlock}
            </aside>
        `;
    }

    function attachSlotPolicyHints() {
        document.querySelectorAll("[data-ad-slot]").forEach((container) => {
            if (!container.getAttribute("data-slot-policy")) {
                container.setAttribute("data-slot-policy", "phase1-no-delivery");
            }
        });
    }

    function injectPolicyStyles() {
        if (document.getElementById("nbs-commercial-slot-style")) return;
        const style = document.createElement("style");
        style.id = "nbs-commercial-slot-style";
        style.textContent = `
            .nbs-commercial-slot{border:1px solid #e9ecef;border-radius:8px;padding:10px 12px;background:#fafafa;}
            .nbs-commercial-slot__meta{margin-bottom:6px;}
            .nbs-commercial-slot__badge{display:inline-block;font-size:12px;line-height:1;padding:4px 6px;border-radius:4px;border:1px solid #adb5bd;color:#495057;background:#fff;}
            .nbs-commercial-slot__media{margin-bottom:8px;}
            .nbs-commercial-slot__imglink{display:block;line-height:0;}
            .nbs-commercial-slot__img{display:block;width:100%;max-height:240px;object-fit:cover;border-radius:6px;background:#eee;}
            .nbs-commercial-slot__content{font-size:13px;color:#6c757d;line-height:1.5;}
            .nbs-commercial-slot__content a{color:#495057;text-decoration:underline;}
            @media (max-width: 991.98px){.nbs-commercial-slot{padding:8px 10px;}.nbs-commercial-slot__img{max-height:200px;}}
        `;
        document.head.appendChild(style);
    }

    function enforceNoDeliveryInPhase1() {
        // Phase1 红线：禁止真实广告脚本注入
        const scriptList = Array.from(document.scripts || []);
        const hit = scriptList.find((s) => /googlesyndication|doubleclick|adsbygoogle/i.test(s.src || ""));
        if (hit) {
            hit.remove();
            console.warn("Phase1 policy: blocked ad delivery script", hit.src || "");
        }
    }

    async function renderAllSlots() {
        injectPolicyStyles();
        attachSlotPolicyHints();
        enforceNoDeliveryInPhase1();
        await loadConfig();
        Object.keys(SLOT_CONFIG.slots).forEach(renderSlot);
    }

    window.MonetizationSlots = {
        renderSlot,
        renderAllSlots,
        getConfig: () => SLOT_CONFIG,
        getRules: () => SLOT_RULES,
    };
})();
