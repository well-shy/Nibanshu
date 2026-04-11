/** 根据后台开关隐藏「赞助与合作」导航与发布页提示（依赖 /api/v1/site/features） */
async function applyPublicSiteFeatures() {
    try {
        const res = await fetch("/api/v1/site/features");
        if (!res.ok) return;
        const body = await res.json();
        const data = body.data || {};
        if (data.sponsor_page_enabled !== false) return;
        document.querySelectorAll(".nav-sponsor-block").forEach((el) => {
            el.style.display = "none";
        });
        document.querySelectorAll(".publish-sponsor-hint").forEach((el) => {
            el.style.display = "none";
        });
    } catch (_) {
        /* 忽略网络错误，保持默认展示 */
    }
}

// 公共：带 token 的请求头
function getAuthHeaders() {
    const token = localStorage.getItem("token");
    return token ? {
        "Authorization": `Bearer ${token}`,
        "Content-Type": "application/json"
    } : {};
}

// 公共导航初始化
async function initCommonNav(pageKey) {
    const container = document.getElementById("nav-root");
    if (!container) return;

    // 加载公共导航片段
    try {
        const res = await fetch("/static/partials/nav.html");
        const html = await res.text();
        container.innerHTML = html;
    } catch (e) {
        console.error("导航加载失败", e);
        return;
    }

    // 登录状态 & 权限页拦截
    try {
        const token = localStorage.getItem("token");
        const isLogin = !!token;
        const text = isLogin ? "我的泥板书" : "登录";
        const link = isLogin ? "/me" : "/login";

        const el = document.getElementById("loginStatus");
        const elMobile = document.getElementById("loginStatusMobile");
        if (el) { el.innerText = text; el.href = link; }
        if (elMobile) { elMobile.innerText = text; elMobile.href = link; }

        const authPaths = ["/me", "/collect", "/history", "/publish", "/setting"];
        if (!isLogin && authPaths.includes(window.location.pathname)) {
            await uiAlert("请先登录");
            location.href = "/login";
        }
    } catch (e) {
        console.error("登录状态异常", e);
    }

    // 当前菜单高亮（桌面 + 手机）
    if (pageKey) {
        document.querySelectorAll('[data-nav]').forEach(a => {
            if (a.getAttribute("data-nav") === pageKey) {
                a.classList.add("fw-bold");
            } else {
                a.classList.remove("fw-bold");
            }
        });
    }

    // 移动端导航滚动交互
    try {
        let lastScrollTop = 0;
        const mobileNav = document.querySelector('.sticky-mobile-nav');
        const mobileMenu = document.getElementById('navbarMobileMenu');
        if (!mobileNav || !mobileMenu) return;

        mobileNav.classList.add('show');
        if (typeof bootstrap === 'undefined' || !bootstrap.Collapse) {
            return;
        }
        const bsCollapse = new bootstrap.Collapse(mobileMenu, {toggle: false});
        window.addEventListener('scroll', () => {
            const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
            bsCollapse.hide();
            if (scrollTop < lastScrollTop && scrollTop > 50) {
                mobileNav.classList.add('show');
            } else if (scrollTop > lastScrollTop) {
                mobileNav.classList.remove('show');
            }
            lastScrollTop = scrollTop;
        });
    } catch (e) {
        console.error("移动导航初始化失败", e);
    }

    await applyPublicSiteFeatures();
}

