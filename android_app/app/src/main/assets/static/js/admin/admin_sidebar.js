const adminSidebarTemplate = `
<div class="sidebar" :class="{ active: sidebarOpen }">
    <div class="sidebar-header">
        <a href="/admin/dashboard" class="logo">
            <div class="logo-icon">
                <i class="fas fa-cog"></i>
            </div>
            <span>后台管理</span>
        </a>
    </div>

    <div class="nav-menu">
        <a href="/admin/dashboard" class="nav-item" :class="{ active: isActive('/admin/dashboard') }">
            <div class="nav-icon"><i class="fas fa-chart-line"></i></div>
            <div class="nav-text">仪表盘</div>
        </a>
        <a href="/admin/tasks" class="nav-item" :class="{ active: isActive('/admin/tasks') }">
            <div class="nav-icon"><i class="fas fa-tasks"></i></div>
            <div class="nav-text">任务管理</div>
        </a>
        <a href="/admin/moods" class="nav-item" :class="{ active: isActive('/admin/moods') }">
            <div class="nav-icon"><i class="fas fa-heart"></i></div>
            <div class="nav-text">心情管理</div>
        </a>
        <a href="/admin/users" class="nav-item" :class="{ active: isActive('/admin/users') }">
            <div class="nav-icon"><i class="fas fa-users"></i></div>
            <div class="nav-text">用户管理</div>
        </a>
        <a href="/admin/admins" class="nav-item" :class="{ active: isActive('/admin/admins') }">
            <div class="nav-icon"><i class="fas fa-user-shield"></i></div>
            <div class="nav-text">管理员管理</div>
        </a>
        <a href="/admin/advertisement/" class="nav-item" :class="{ active: isActive('/admin/advertisement/') }">
            <div class="nav-icon"><i class="fas fa-ad"></i></div>
            <div class="nav-text">广告管理</div>
        </a>
    </div>

    <div class="user-info">
        <div class="user-avatar">{{ currentUser.username ? currentUser.username.charAt(0).toUpperCase() : 'A' }}</div>
        <div>
            <div class="user-name">{{ currentUser.username || '管理员' }}</div>
            <div class="user-role">{{ currentUser.role || '管理员' }}</div>
        </div>
    </div>
</div>
`;

Vue.component('admin-sidebar', {
    template: adminSidebarTemplate,
    props: {
        sidebarOpen: {
            type: Boolean,
            default: false
        },
        currentUser: {
            type: Object,
            default: () => ({
                username: '',
                role: 'admin'
            })
        }
    },
    data() {
        return {
            currentRoute: window.location.pathname
        };
    },
    methods: {
        isActive(route) {
            return this.currentRoute === route;
        },
        logout() {
            if (confirm('确定要退出登录吗？')) {
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                window.location.href = '/auth/signup';
            }
        }
    },
    mounted() {
        window.addEventListener('popstate', () => {
            this.currentRoute = window.location.pathname;
        });
    }
});