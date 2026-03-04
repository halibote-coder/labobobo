new Vue({
    el: '#mobileFavoritesApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        favorites: [],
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
        this.loadFavorites();
    },
    methods: {
        loadFavorites() {
            this.loading = true;
            axios.get('/mobile/favorites/list', {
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
                        this.favorites = response.data.data.favorites || [];
                    } else {
                        this.favorites = this.favorites.concat(response.data.data.favorites || []);
                    }
                    this.hasMore = response.data.has_more;
                } else {
                    window.showNotification(response.data.message, 'error');
                }
            }).catch(error => {
                console.error('加载收藏失败:', error);
                window.showNotification('加载收藏失败', 'error');
            }).finally(() => {
                this.loading = false;
                this.loadingMore = false;
            });
        },

        loadMore() {
            if (this.loadingMore || !this.hasMore) return;
            this.currentPage++;
            this.loadingMore = true;
            this.loadFavorites();
        },

        deleteFavorite(favorite) {
            window.confirmDialog('确定要删除这个收藏吗？', () => {
                axios.delete(`/mobile/favorites/${favorite.id}`, {
                    headers: {
                        'Authorization': 'Bearer ' + this.token
                    }
                }).then(response => {
                    if (response.data.code === 0) {
                        this.favorites = this.favorites.filter(item => item.id !== favorite.id);
                        this.totalCount--;
                        window.showNotification('删除成功', 'success');
                    } else {
                        window.showNotification(response.data.message, 'error');
                    }
                }).catch(error => {
                    console.error('删除收藏失败:', error);
                    window.showNotification('删除收藏失败', 'error');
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
