/**
 * 全站居中弹窗：替代原生 alert / confirm，样式与 ui_tokens 对齐。
 * 依赖：在业务脚本之前引入本文件。
 */
(function () {
    "use strict";

    function escapeHtml(text) {
        return String(text ?? "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#39;");
    }

    let _resolveFn = null;
    let _mode = "alert";
    let _bound = false;

    function closeModal() {
        const root = document.getElementById("uiSiteModalRoot");
        if (!root) return;
        const active = document.activeElement;
        if (active && root.contains(active)) {
            active.blur();
        }
        root.classList.remove("is-open");
        root.setAttribute("aria-hidden", "true");
        document.body.classList.remove("ui-site-modal-open");
    }

    function finish(value) {
        if (!_resolveFn) return;
        const fn = _resolveFn;
        _resolveFn = null;
        closeModal();
        fn(value);
    }

    function bindRoot(root) {
        if (_bound) return;
        _bound = true;
        const backdrop = root.querySelector(".ui-site-modal__backdrop");
        const ok = document.getElementById("uiSiteModalOk");
        const cancel = document.getElementById("uiSiteModalCancel");

        ok.addEventListener("click", function () {
            if (_mode === "confirm") finish(true);
            else finish(undefined);
        });
        cancel.addEventListener("click", function () {
            finish(false);
        });
        backdrop.addEventListener("click", function () {
            if (_mode === "confirm") finish(false);
            else finish(undefined);
        });
        document.addEventListener("keydown", function (e) {
            if (!root.classList.contains("is-open")) return;
            if (e.key === "Escape") {
                e.preventDefault();
                if (_mode === "confirm") finish(false);
                else finish(undefined);
            }
        });
    }

    function ensureRoot() {
        let root = document.getElementById("uiSiteModalRoot");
        if (root) return root;
        root = document.createElement("div");
        root.id = "uiSiteModalRoot";
        root.className = "ui-site-modal";
        root.setAttribute("aria-hidden", "true");
        root.innerHTML =
            '<div class="ui-site-modal__backdrop" data-ui-site-modal-dismiss="1"></div>' +
            '<div class="ui-site-modal__dialog" role="dialog" aria-modal="true" aria-labelledby="uiSiteModalTitle">' +
            '<div class="ui-site-modal__header">' +
            '<h2 id="uiSiteModalTitle" class="ui-site-modal__title"></h2>' +
            "</div>" +
            '<div id="uiSiteModalBody" class="ui-site-modal__body"></div>' +
            '<div class="ui-site-modal__footer">' +
            '<button type="button" class="btn btn-outline-secondary ui-site-modal__btn-cancel" id="uiSiteModalCancel">取消</button>' +
            '<button type="button" class="btn btn-dark ui-site-modal__btn-ok" id="uiSiteModalOk">确定</button>' +
            "</div>" +
            "</div>";
        document.body.appendChild(root);
        bindRoot(root);
        return root;
    }

    function openModal() {
        const root = document.getElementById("uiSiteModalRoot");
        root.classList.add("is-open");
        root.setAttribute("aria-hidden", "false");
        document.body.classList.add("ui-site-modal-open");
        const ok = document.getElementById("uiSiteModalOk");
        if (ok) window.setTimeout(function () { ok.focus(); }, 0);
    }

    window.uiAlert = function (message, options) {
        const opts = options || {};
        return new Promise(function (resolve) {
            ensureRoot();
            _mode = "alert";
            _resolveFn = resolve;
            document.getElementById("uiSiteModalTitle").textContent = opts.title || "提示";
            document.getElementById("uiSiteModalBody").innerHTML =
                '<p class="ui-site-modal__text">' + escapeHtml(String(message ?? "")) + "</p>";
            document.getElementById("uiSiteModalCancel").style.display = "none";
            document.getElementById("uiSiteModalOk").textContent = opts.okText || "确定";
            openModal();
        });
    };

    window.uiConfirm = function (message, options) {
        const opts = options || {};
        return new Promise(function (resolve) {
            ensureRoot();
            _mode = "confirm";
            _resolveFn = resolve;
            document.getElementById("uiSiteModalTitle").textContent = opts.title || "确认";
            document.getElementById("uiSiteModalBody").innerHTML =
                '<p class="ui-site-modal__text">' + escapeHtml(String(message ?? "")) + "</p>";
            const cancel = document.getElementById("uiSiteModalCancel");
            cancel.style.display = "";
            cancel.textContent = opts.cancelText || "取消";
            document.getElementById("uiSiteModalOk").textContent = opts.okText || "确定";
            openModal();
        });
    };
})();
