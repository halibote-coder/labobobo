new Vue({
    el: '#mobileServicesApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        stats: {
            message_count: 0,
            favorite_count: 0,
            comment_count: 0,
            browsing_history_count: 0,
            badge_count: 0,
            achievement_points: 0,
            certification: null,
            available_tables: {}
        },

        loading: false
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/auth/signup';
            return;
        }
        this.loadStats();
    },
    methods: {
        loadStats() {
            this.loading = true;
            axios.get('/mobile/services/stats', {
                headers: {
                    'Authorization': 'Bearer ' + this.token
                }
            }).then(response => {
                if (response.data.code === 0) {
                    this.stats = response.data.data;
                } else {
                    window.showNotification(response.data.message, 'error');
                }
            }).catch(error => {
                console.error('加载统计信息失败:', error);
                window.showNotification('加载统计信息失败', 'error');
            }).finally(() => {
                this.loading = false;
            });
        },

        navigateTo(type) {
            switch (type) {
                case 'messages':
                    if (!this.stats.available_tables || !this.stats.available_tables.messages) {
                        window.showNotification('消息功能暂未开放', 'info');
                        return;
                    }
                    window.location.href = '/mobile/messages/';
                    break;
                case 'favorites':
                    if (!this.stats.available_tables || !this.stats.available_tables.favorites) {
                        window.showNotification('收藏功能暂未开放', 'info');
                        return;
                    }
                    window.location.href = '/mobile/favorites/';
                    break;
                case 'comments':
                    if (!this.stats.available_tables || !this.stats.available_tables.comments) {
                        window.showNotification('评论功能暂未开放', 'info');
                        return;
                    }
                    window.location.href = '/mobile/comments/';
                    break;
                case 'applications':
                    if (!this.stats.available_tables || !this.stats.available_tables.applications) {
                        window.showNotification('应用中心暂未开放', 'info');
                        return;
                    }
                    window.showNotification('应用中心暂未开放', 'info');
                    break;
                case 'games':
                    if (!this.stats.available_tables || !this.stats.available_tables.games) {
                        window.showNotification('游戏中心暂未开放', 'info');
                        return;
                    }
                    window.showNotification('游戏中心暂未开放', 'info');
                    break;
                case 'browsing-history':
                    if (!this.stats.available_tables || !this.stats.available_tables.browsing_history) {
                        window.showNotification('浏览历史功能暂未开放', 'info');
                        return;
                    }
                    window.location.href = '/mobile/browsing-history/';
                    break;
                case 'badges':
                    if (!this.stats.available_tables || !this.stats.available_tables.user_badges) {
                        window.showNotification('徽章功能暂未开放', 'info');
                        return;
                    }
                    window.showNotification('徽章功能暂未开放', 'info');
                    break;
                case 'achievement':
                    window.showNotification('成就分功能暂未开放', 'info');
                    break;
                case 'certification':
                    if (!this.stats.available_tables || !this.stats.available_tables.user_certifications) {
                        window.showNotification('认证功能暂未开放', 'info');
                        return;
                    }
                    window.showNotification('认证功能暂未开放', 'info');
                    break;
            }
        }
    }
});
