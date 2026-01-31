const sidebarTemplate = `
<aside class="sidebar" >
    <div class="sidebar-header">
        <div class="sidebar-logo">
            <i class="fas fa-th-large"></i>
        </div>
        <h3>任务管理</h3>
    </div>

    <nav class="sidebar-nav">
        <a href="/tasks/index" class="nav-item" :class="{ active: currentRoute === '/tasks/index' }">
            <i class="fas fa-tasks"></i>
            <span>任务清单</span>
            <div class="sidebar-tooltip">任务清单</div>
        </a>

        <a href="/" class="nav-item" :class="{ active: currentRoute === '/' }">
            <i class="fas fa-calendar-alt"></i>
            <span>象限视图</span>
            <div class="sidebar-tooltip">象限视图</div>
        </a>

        <a href="/tasks/reports" class="nav-item" :class="{ active: currentRoute === '/tasks/reports' }">
            <i class="fas fa-chart-bar"></i>
            <span>统计报告</span>
            <div class="sidebar-tooltip">统计报告</div>
        </a>

        <div class="nav-item-divider"></div>

        <a href="/onenote/index" class="nav-item" :class="{ active: currentRoute === '/onenote/index' }">
            <i class="fas fa-star"></i>
            <span>ONENOTE</span>
            <div class="sidebar-tooltip">ONENOTE</div>
        </a>

        <a href="/tasks/list/today" class="nav-item" :class="{ active: currentRoute === '/tasks/list/today' }">
            <i class="fas fa-sun"></i>
            <span>今日任务</span>
            <div class="sidebar-tooltip">今日任务</div>
        </a>

        <a href="/tasks/completed" class="nav-item" :class="{ active: currentRoute === '/tasks/completed' }">
            <i class="fas fa-check-circle"></i>
            <span>已完成</span>
            <div class="sidebar-tooltip">已完成</div>
        </a>
    </nav>

    <div class="sidebar-footer">
        <div class="user-profile">
            <div class="user-avatar"></div>
            <div class="user-info-sidebar">
                <h4>{{ currentUser ? currentUser.name : '用户' }}</h4>
                <p>普通用户</p>
            </div>
        </div>
    </div>
</aside>
`;



/**
 * 左边栏组件
 */
Vue.component('app-sidebar', {
    template: sidebarTemplate,
    props: {
        collapsed: {
            type: Boolean,
            default: false
        },
        stats: {
            type: Object,
            default: () => ({
                total_tasks: 0,
                completed_tasks: 0
            })
        },
        currentUser: {
            type: Object,
            default: () => ({
                name: authInfo.user.username
            })
        },
        currentRoute: {
            type: String,
            default: '/'
        }
    },
    data() {

        return {
            navItems: [
                {id: 1, name: '象限视图', icon: 'fas fa-tasks', route: '/tasks/index'},
                {id: 2, name: '任务清单', icon: 'fas fa-calendar-alt', route: '/', badge: 'total_tasks'},
                {id: 3, name: '统计报告', icon: 'fas fa-chart-bar', route: '/tasks/reports'},
                {id: 4, name: '重要任务', icon: 'fas fa-star', route: '/tasks/important', badge: 'important'},
                {id: 5, name: '今日任务', icon: 'fas fa-sun', route: '/tasks/today'},
                {
                    id: 6,
                    name: '已完成',
                    icon: 'fas fa-check-circle',
                    route: '/tasks/completed',
                    badge: 'completed_tasks'
                }
            ]
        };
    },
    computed: {
        // 获取重要任务数量
        importantTasksCount() {
            // 这里可以调用父组件的方法或自己计算
            return 0;
        },

    },
    methods: {
        getImportantTasksCount() {
            // 如果有重要任务数据，计算并返回
            // 这是一个示例方法，实际实现需要根据数据源调整
            return 0;
        },

        getBadgeCount(item) {
            if (!item.badge) return 0;

            if (item.badge === 'important') {
                return this.getImportantTasksCount();
            }

            return this.stats[item.badge] || 0;
        },

        isActive(item) {
            return this.currentRoute === item.route;
        }
    },
    mounted() {
        // 移动设备自动收起边栏
        if (window.innerWidth <= 768) {
            this.$emit('toggle');
        }
    },
    watch: {
        collapsed(newVal) {
            // 保存状态到localStorage
            localStorage.setItem('sidebarCollapsed', newVal);
        }

    }
});