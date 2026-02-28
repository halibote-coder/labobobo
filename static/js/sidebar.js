const sidebarTemplate = `
<aside class="sidebar" >
    <div class="sidebar-header">
        <div class="sidebar-logo">
            <i class="fas fa-th-large"></i>
        </div>
        <h3>任务管理</h3>
    </div>

    <nav class="sidebar-nav">
        <div class="nav-category">
            <div class="nav-category-title">
                <i class="fas fa-tasks"></i>
                <span>任务类</span>
            </div>
            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/tasks/index') }"
               @click="handleNavigate('/tasks/index')">
                <i class="fas fa-list"></i>
                <span>任务清单</span>
                <div class="sidebar-tooltip">任务清单</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/') }"
               @click="handleNavigate('/')">
                <i class="fas fa-th-large"></i>
                <span>象限视图</span>
                <div class="sidebar-tooltip">象限视图</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/tasks/calendar') }"
               @click="handleNavigate('/tasks/calendar')">
                <i class="fas fa-calendar-alt"></i>
                <span>日历视图</span>
                <div class="sidebar-tooltip">日历视图</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/tasks/today') }"
               @click="handleNavigate('/tasks/today')">
                <i class="fas fa-calendar-day"></i>
                <span>今日任务</span>
                <div class="sidebar-tooltip">今日任务</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/tasks/week') }"
               @click="handleNavigate('/tasks/week')">
                <i class="fas fa-calendar-week"></i>
                <span>7天内任务</span>
                <div class="sidebar-tooltip">7天内任务</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/tasks/overdue') }"
               @click="handleNavigate('/tasks/overdue')">
                <i class="fas fa-exclamation-circle"></i>
                <span>已逾期任务</span>
                <div class="sidebar-tooltip">已逾期任务</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/tasks/completed') }"
               @click="handleNavigate('/tasks/completed')">
                <i class="fas fa-check-circle"></i>
                <span>已完成</span>
                <div class="sidebar-tooltip">已完成</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/tasks/stats') }"
               @click="handleNavigate('/tasks/stats')">
                <i class="fas fa-chart-bar"></i>
                <span>统计报告</span>
                <div class="sidebar-tooltip">统计报告</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/mobile/tasks/index') }"
               @click="handleNavigate('/mobile/tasks/index')">
                <i class="fas fa-mobile-alt"></i>
                <span>手机端</span>
                <div class="sidebar-tooltip">手机端</div>
            </a>
        </div>

        <div class="nav-category">
            <div class="nav-category-title">
                <i class="fas fa-book"></i>
                <span>ONENOTE类</span>
            </div>
            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/onenote/index') }"
               @click="handleNavigate('/onenote/index')">
                <i class="fas fa-star"></i>
                <span>ONENOTE</span>
                <div class="sidebar-tooltip">ONENOTE</div>
            </a>
        </div>

        <div class="nav-category">
            <div class="nav-category-title">
                <i class="fas fa-users"></i>
                <span>朋友圈类</span>
            </div>
            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/mood/index') }"
               @click="handleNavigate('/mood/index')">
                <i class="fas fa-sun"></i>
                <span>朋友圈</span>
                <div class="sidebar-tooltip">朋友圈</div>
            </a>

            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/mobile/mood/index') }"
               @click="handleNavigate('/mobile/mood/index')">
                <i class="fas fa-mobile-alt"></i>
                <span>手机端</span>
                <div class="sidebar-tooltip">手机端</div>
            </a>
        </div>

        <div class="nav-category">
            <div class="nav-category-title">
                <i class="fas fa-shopping-cart"></i>
                <span>商城类</span>
            </div>
            <a href="javascript:void(0)" 
               class="nav-item" 
               :class="{ active: isActive('/api/shop/index') }"
               @click="handleNavigate('/api/shop/index')">
                <i class="fas fa-store"></i>
                <span>商城</span>
                <div class="sidebar-tooltip">商城</div>
            </a>
        </div>
    </nav>

    <div class="sidebar-footer">
            <div class="user-profile" @mouseenter="showUserMenu = true" ref="userProfile">
                <div class="user-avatar" :style="currentUser && currentUser.avatar ? { backgroundImage: 'url(' + currentUser.avatar + ')', backgroundSize: 'cover', backgroundPosition: 'center' } : {}">
                    {{ (!currentUser || !currentUser.avatar) && (currentUser && currentUser.name ? currentUser.name.charAt(0).toUpperCase() : 'U') }}
                </div>
                <div class="user-info-sidebar">
                    <h4>{{ currentUser ? currentUser.name : '用户' }}</h4>
                    <p>普通用户</p>
                </div>
                
                <!-- 用户菜单 -->
                <div v-if="showUserMenu" class="user-menu" ref="userMenu" @mouseenter="showUserMenu = true" @mouseleave="showUserMenu = false">
                    <a href="javascript:void(0)" class="user-menu-item" @click="goToProfile">
                        <i class="fas fa-user"></i> 个人资料
                    </a>
                    <a href="javascript:void(0)" class="user-menu-item" @click="goToChangePassword">
                        <i class="fas fa-lock"></i> 修改密码
                    </a>
                    <a href="javascript:void(0)" class="user-menu-item" @click="goToFeedback">
                        <i class="fas fa-comment-dots"></i> 问题反馈
                    </a>
                    <a href="javascript:void(0)" class="user-menu-item" @click="goToVersionLog">
                        <i class="fas fa-history"></i> 版本日志
                    </a>
                    <div class="user-menu-divider"></div>
                    <a href="javascript:void(0)" class="user-menu-item logout-item" @click="logout">
                        <i class="fas fa-sign-out-alt"></i> 退出登录
                    </a>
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
        }
    },
    data() {
        return {
            currentRoute: '/',
            showUserMenu: false,
            navItems: [
                {id: 1, name: '象限视图', icon: 'fas fa-tasks', route: '/tasks/index'},
                {id: 2, name: '任务清单', icon: 'fas fa-calendar-alt', route: '/', badge: 'total_tasks'},
                {id: 3, name: '统计报告', icon: 'fas fa-chart-bar', route: '/tasks/reports'},
                {id: 4, name: 'ONENOTE', icon: 'fas fa-star', route: '/onenote/index', badge: 'important'},
                {id: 5, name: '朋友圈', icon: 'fas fa-sun', route: '/mood/index'},
                {
                    id: 6,
                    name: '已完成',
                    icon: 'fas fa-check-circle',
                    route: '/tasks/completed',
                    badge: 'completed_tasks'
                },
                {
                    id: 7,
                    name: '任务统计',
                    icon: 'fas fa-chart-pie',
                    route: '/tasks/stats'
                },
                {
                    id: 8,
                    name: '站内信',
                    icon: 'fas fa-envelope',
                    route: '/messages/index'
                }
            ]
        };
    },
    created() {
        // 初始化当前路由
        this.currentRoute = window.location.pathname;
    },
    computed: {
        // 获取重要任务数量
        importantTasksCount() {
            return 0;
        }
    },
    methods: {
        handleNavigate(route) {
            this.currentRoute = route;

            // 如果是 Vue Router 应用，使用 router.push
            if (this.$router) {
                this.$router.push(route);
            } else {
                // 如果是传统多页面应用，直接跳转
                window.location.href = route;
            }

            // 触发导航事件
            this.$emit('navigate', route);
        },

        isActive(route) {
            if (route === '/') {
                return this.currentRoute === '/';
            }
            return this.currentRoute.startsWith(route);
        },

        getImportantTasksCount() {
            return 0;
        },

        getBadgeCount(item) {
            if (!item.badge) return 0;

            if (item.badge === 'important') {
                return this.getImportantTasksCount();
            }

            return this.stats[item.badge] || 0;
        },

        // 跳转到个人资料
        goToProfile() {
            this.showUserMenu = false;
            window.location.href = '/user/index';
        },

        // 跳转到修改密码
        goToChangePassword() {
            this.showUserMenu = false;
            window.location.href = '/user/index?tab=password';
        },

        // 跳转到问题反馈
        goToFeedback() {
            this.showUserMenu = false;
            // 跳转到反馈页面
            window.location.href = '/feedback/index';
        },

        // 跳转到版本日志
        goToVersionLog() {
            this.showUserMenu = false;
            window.showNotification('版本日志功能即将上线', 'info');
        },

        // 退出登录
        logout() {
            this.showUserMenu = false;
            if (window.confirmDialog('确定要退出登录吗？', () => {
                // 清除认证信息
                localStorage.removeItem('auth_token');
                localStorage.removeItem('user_info');
                // 跳转到登录页
                window.location.href = '/auth/signup';
            }));
        },

        // 更新用户菜单位置
        updateUserMenuPosition() {
            const userProfile = this.$refs.userProfile;
            const userMenu = this.$refs.userMenu;
            
            if (userProfile && userMenu) {
                const profileRect = userProfile.getBoundingClientRect();
                const menuHeight = userMenu.offsetHeight;
                
                // 计算菜单位置，确保菜单完全显示
                let topPosition = profileRect.top - menuHeight - 10;
                
                // 如果菜单位置过高，调整到下方
                if (topPosition < 0) {
                    topPosition = profileRect.bottom + 10;
                }
                
                userMenu.style.position = 'fixed';
                userMenu.style.top = `${topPosition}px`;
                userMenu.style.left = `${profileRect.right + 10}px`;
                userMenu.style.bottom = 'auto';
            }
        }
    },
    mounted() {
        // 监听浏览器URL变化
        window.addEventListener('popstate', () => {
            this.currentRoute = window.location.pathname;
        });

        // 移动设备自动收起边栏
        if (window.innerWidth <= 768) {
            this.$emit('toggle');
        }
    },
    watch: {
        // 监听菜单显示状态变化
        showUserMenu(newVal) {
            if (newVal) {
                this.$nextTick(() => {
                    this.updateUserMenuPosition();
                });
            }
        },
        collapsed(newVal) {
            localStorage.setItem('sidebarCollapsed', newVal);
        }
    }
});