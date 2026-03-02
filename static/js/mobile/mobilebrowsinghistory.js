new Vue({
    el: '#mobileBrowsingHistoryApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        history: [],
        totalCount: 0,
        loading: false,
        loadingMore: false,
        hasMore: false,
        currentPage: 1,
        pageSize: 20
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/auth/signup';
            return;
        }
        this.loadHistory();
    },
    methods: {
        loadHistory() {
            this.loading = true;
            axios.get('/mobile/browsing-history/list', {
                headers: {
                    'Authorization': 'Bearer ' + this.token
                },
                params: {
                    page: this.currentPage,
                    page_size: this.pageSize
                }
            }).then(response => {
                if (response.data.code === 0) {
                    if (this.currentPage === 1) {
                        this.history = response.data.data.history || [];
                    } else {
                        this.history = this.history.concat(response.data.data.history || []);
                    }
                    this.hasMore = response.data.has_more;
                } else {
                    window.showNotification(response.data.message, 'error');
                }
            }).catch(error => {
                console.error('加载浏览历史失败:', error);
                window.showNotification('加载浏览历史失败', 'error');
            }).finally(() => {
                this.loading = false;
                this.loadingMore = false;
            });
        },

        loadMore() {
            if (this.loadingMore || !this.hasMore) return;
            this.currentPage++;
            this.loadingMore = true;
            this.loadHistory();
        },

        deleteHistory(item) {
            window.confirmDialog('确定要删除这条浏览历史吗？', () => {
                axios.delete(`/mobile/browsing-history/${item.id}`, {
                    headers: {
                        'Authorization': 'Bearer ' + this.token
                    }
                }).then(response => {
                    if (response.data.code === 0) {
                        this.history = this.history.filter(h => h.id !== item.id);
                        this.totalCount--;
                        window.showNotification('删除成功', 'success');
                    } else {
                        window.showNotification(response.data.message, 'error');
                    }
                }).catch(error => {
                    console.error('删除浏览历史失败:', error);
                    window.showNotification('删除浏览历史失败', 'error');
                });
            });
        },

        clearHistory() {
            window.confirmDialog('确定要清空所有浏览历史吗？', () => {
                axios.delete('/mobile/browsing-history/clear', {
                    headers: {
                        'Authorization': 'Bearer ' + this.token
                    }
                }).then(response => {
                    if (response.data.code === 0) {
                        this.history = [];
                        this.currentPage = 1;
                        this.hasMore = false;
                        window.showNotification('清空成功', 'success');
                    } else {
                        window.showNotification(response.data.message, 'error');
                    }
                }).catch(error => {
                    console.error('清空浏览历史失败:', error);
                    window.showNotification('清空浏览历史失败', 'error');
                });
            });
        },

        viewMood(moodId) {
            window.location.href = `/mobile/mood/detail?mood_id=${moodId}`;
        },

        goBack() {
            window.location.href = '/mobile/services/';
        },

        formatTime(time) {
            if (!time) return '';
            const date = new Date(time);
            const now = new Date();
            const diff = now - date;

            const minute = 60 * 1000;
            const hour = 60 * minute;
            const day = 24 * hour;

            if (diff < minute) {
                return '刚刚';
            } else if (diff < hour) {
                return Math.floor(diff / minute) + '分钟前';
            } else if (diff < day) {
                return Math.floor(diff / hour) + '小时前';
            } else if (diff < 7 * day) {
                return Math.floor(diff / day) + '天前';
            } else {
                const year = date.getFullYear();
                const month = String(date.getMonth() + 1).padStart(2, '0');
                const dayStr = String(date.getDate()).padStart(2, '0');
                return `${year}-${month}-${dayStr}`;
            }
        }
    }
});
