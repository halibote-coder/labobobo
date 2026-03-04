const popTemplate = `
<div class="overdue-alert" :class="[position, { 'collapsed': collapsed, 'visible': visible }]">
    <!-- 标题栏 -->
    <div class="alert-header" @click="toggleCollapse">
        <div class="alert-title">
            <i class="fas fa-exclamation-triangle"></i>
            <span v-if="!collapsed">任务逾期提醒</span>
            <span class="badge" :class="getBadgeClass()">{{ count }}</span>
            <span class="critical-count" v-if="criticalCount > 0 && !collapsed">
                <i class="fas fa-fire"></i> {{ criticalCount }} 紧急
            </span>
        </div>
        <div class="alert-actions">
            <button class="btn-icon small" @click.stop="toggleVisible" title="隐藏提醒">
                <i class="fas" :class="visible ? 'fa-eye-slash' : 'fa-eye'"></i>
            </button>
            <button class="btn-icon small" @click.stop="toggleCollapse" title="收起/展开">
                <i class="fas" :class="collapsed ? 'fa-chevron-up' : 'fa-chevron-down'"></i>
            </button>
            <button class="btn-icon small" @click.stop="openSettings" title="设置">
                <i class="fas fa-cog"></i>
            </button>
        </div>
    </div>
    
    <!-- 内容区域 -->
    <div class="alert-content" v-if="!collapsed">
        <!-- 统计信息 -->
        <div class="alert-stats" v-if="count > 0">
            <div class="stat-item">
                <span class="stat-label">总逾期:</span>
                <span class="stat-value">{{ count }}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">严重逾期:</span>
                <span class="stat-value critical">{{ criticalCount }}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">即将到期:</span>
                <span class="stat-value warning">{{ upcomingCount }}</span>
            </div>
        </div>

        <!-- 无逾期任务 -->
        <div class="empty-state" v-else>
            <i class="fas fa-check-circle"></i>
            <p>没有逾期任务</p>
            <small>最近检查: {{ formatTime(lastCheckTime) }}</small>
        </div>
        
        <!-- 操作按钮 -->
        <div class="alert-actions-footer">
            <button class="btn-small" @click="checkNow">
                <i class="fas fa-sync-alt"></i> 立即检查
            </button>
            <button class="btn-small" @click="viewAllOverdue" v-if="count > 0">
                <i class="fas fa-list"></i> 查看全部
            </button>
            <!-- 添加手动关闭按钮 -->
            <button class="btn-small" @click="closeAlert" title="关闭提醒">
                <i class="fas fa-times-circle"></i> 关闭
            </button>
        </div>
    </div>
    
    <!-- 角标（收起时显示） -->
    <div class="alert-badge" v-if="collapsed && count > 0" @click="toggleCollapse">
        <i class="fas fa-exclamation-triangle"></i>
        <span class="badge-count">{{ count }}</span>
    </div>
</div>
`;
Vue.component('app-overdue-alert', {
    template: popTemplate,
    props: {
        tasks: {
            type: Array,
            default: () => []
        },
        overduestats:{
            type: Object,
            default: () => ({
                one_day: 0,
                three_day: 0
            })
        },
        position: {
            type: String,
            default: 'bottom-right'
        },
        collapsed: {
            type: Boolean,
            default: false
        },
        settings: {
            type: Object,
            default: () => ({})
        },
        lastCheckTime: {
            type: Date,
            default: null
        },
        visible: {
            type: Boolean,
            default: true
        }
    },
    computed: {
        count() {
            //总逾期
            return this.overduestats.all_day;
        },
        criticalCount() {
            //逾期三天
            return this.overduestats.three_day;
        },
        upcomingCount() {
             //逾期一天
            return this.overduestats.one_day;
        }
    },
    created() {
        this.loadoverdueStats();
    },
    mounted() {
        this.setupAutoClose();
    },
    methods: {
        toggleCollapse() {
            this.$emit('toggle-collapse');
        },
        toggleVisible() {
            this.$emit('toggle-visible');
        },
        getBadgeClass() {
            if (this.criticalCount > 0) return 'badge-critical';
            if (this.count > 0) return 'badge-warning';
            return 'badge-info';
        },
        getQuadrantIcon(quadrant) {
            const icons = {
                '1': 'fa-exclamation-triangle',
                '2': 'fa-star',
                '3': 'fa-clock',
                '4': 'fa-coffee'
            };
            return icons[quadrant] || 'fa-tasks';
        },
        getSeverity(dueDate) {
            if (!dueDate) return 'info';

            const days = this.getOverdueDays(dueDate);
            if (days === 0) return 'warning';
            if (days <= 2) return 'danger';
            if (days <= 5) return 'severe';
            return 'critical';
        },
        getOverdueDays(dueDate) {
            const now = new Date();
            const due = new Date(dueDate);
            const diffTime = now - due;
            const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24));
            return Math.max(0, diffDays);
        },
        getOverdueText(dueDate) {
            const days = this.getOverdueDays(dueDate);
            if (days === 0) return '今天到期';
            if (days === 1) return '逾期1天';
            return `逾期${days}天`;
        },
        formatDate(dateString) {
            if (!dateString) return '';
            const date = new Date(dateString);
            return date.toLocaleDateString('zh-CN');
        },
        formatTime(date) {
            if (!date) return '从未检查';
            const d = new Date(date);
            return d.toLocaleTimeString('zh-CN', {
                hour: '2-digit',
                minute: '2-digit'
            });
        },
        completeTask(task) {
            this.$emit('complete-task', task);
        },
        postponeTask(task) {
            this.$emit('postpone-task', task);
        },
        viewTask(task) {
            this.$emit('view-task', task);
        },
        checkNow() {
            this.$emit('check-now');
        },
        viewAllOverdue() {
            // 跳转到过滤的页面或展开所有任务
            window.location.href = '/tasks/index';
        },
        dismissAll() {
            if (confirm(`确定要忽略所有 ${this.count} 个逾期任务吗？`)) {
                this.$emit('dismiss-all');
            }
        },
        openSettings() {
            this.$emit('open-settings');
        },
        setupAutoClose() {
            // 5秒后自动关闭
            setTimeout(() => {
                if (this.visible) {
                    this.closeAlert();
                }
            }, 5000);
        },
        // 手动关闭弹框
        closeAlert() {
            this.$emit('close-alert');
        },

        async loadoverdueStats() {
            try {
                const response = await axios.get('/api/listtask/overdue');
                this.overduestats = response.data;
            } catch (error) {
                console.error('加载统计数据失败:', error);
            }
        }
    }
});