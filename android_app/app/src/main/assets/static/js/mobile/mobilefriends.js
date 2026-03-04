new Vue({
    el: '#mobileFriendsApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        friends: [],
        friendRequests: [],
        loading: false,
        loadingMore: false,
        hasMore: true,
        currentPage: 1,
        pageSize: 20,
        total: 0,

        showAddFriend: false,
        addFriendForm: {
            friend_id: '',
            message: ''
        }
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/auth/signup';
            return;
        }
        this.loadFriendRequests();
        this.loadFriends();
        this.setupScrollListener();
    },
    beforeDestroy() {
        this.removeScrollListener();
    },
    methods: {
        setupScrollListener() {
            const scrollHandler = () => {
                const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
                const windowHeight = window.innerHeight;
                const documentHeight = document.documentElement.scrollHeight;

                if (scrollTop + windowHeight >= documentHeight - 100 && !this.loading && !this.loadingMore && this.hasMore) {
                    this.loadMore();
                }
            };

            window.addEventListener('scroll', scrollHandler);
            this.scrollHandler = scrollHandler;
        },

        removeScrollListener() {
            if (this.scrollHandler) {
                window.removeEventListener('scroll', this.scrollHandler);
            }
        },

        goBack() {
            window.location.href = '/mobile/mood/index';
        },

        async loadFriendRequests() {
            try {
                const response = await fetch('/mobile/friends/listfriendrequest', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.friendRequests = result.data.requests || [];
                }
            } catch (error) {
                console.error('加载好友请求失败:', error);
            }
        },

        async handleRequest(requestId, action) {
            const confirmed = await window.confirmDialog(
                action === 'accept' ? '确认接受此好友请求？' : '确认拒绝此好友请求？'
            );

            if (!confirmed) return;

            try {
                const response = await fetch(`/mobile/friends/updatefriendrequest/${requestId}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        action: action
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    window.showNotification(result.message, 'success');
                    this.friendRequests = this.friendRequests.filter(req => req.id !== requestId);
                    if (action === 'accept') {
                        this.loadFriends();
                    }
                } else {
                    window.showNotification(result.message || '操作失败', 'error');
                }
            } catch (error) {
                console.error('处理好友请求失败:', error);
                window.showNotification('操作失败', 'error');
            }
        },

        formatTime(timeStr) {
            if (!timeStr) return '';
            const date = new Date(timeStr);
            const now = new Date();
            const diff = now - date;
            const minutes = Math.floor(diff / 60000);
            const hours = Math.floor(diff / 3600000);
            const days = Math.floor(diff / 86400000);

            if (minutes < 1) return '刚刚';
            if (minutes < 60) return `${minutes}分钟前`;
            if (hours < 24) return `${hours}小时前`;
            if (days < 7) return `${days}天前`;
            return date.toLocaleDateString('zh-CN');
        },

        async loadFriends() {
            this.loading = true;
            this.currentPage = 1;
            try {
                const response = await fetch(`/mobile/friends/listfriend?page=${this.currentPage}&pageSize=${this.pageSize}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.friends = result.data.friends || [];
                    this.hasMore = result.data.has_more;
                    this.total = result.data.total || 0;
                }
            } catch (error) {
                console.error('加载好友失败:', error);
                window.showNotification('加载好友失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        async loadMore() {
            if (this.loadingMore || !this.hasMore) return;

            this.loadingMore = true;
            this.currentPage++;
            try {
                const response = await fetch(`/mobile/friends/listfriend?page=${this.currentPage}&pageSize=${this.pageSize}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.friends = [...this.friends, ...(result.data.friends || [])];
                    this.hasMore = result.data.has_more;
                }
            } catch (error) {
                console.error('加载更多好友失败:', error);
                window.showNotification('加载更多失败', 'error');
            } finally {
                this.loadingMore = false;
            }
        },

        visitUser(userId) {
            window.location.href = `/mobile/user/visit?userid=${userId}`;
        },

        async sendFriendRequest() {
            if (!this.addFriendForm.friend_id.trim()) {
                window.showNotification('请输入用户ID', 'error');
                return;
            }

            const friendId = parseInt(this.addFriendForm.friend_id);
            if (friendId === this.currentUser.id) {
                window.showNotification('不能添加自己为好友', 'error');
                return;
            }

            try {
                const response = await fetch('/mobile/friends/insertfriendrequest', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        friend_id: friendId,
                        message: this.addFriendForm.message
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    window.showNotification('好友请求已发送', 'success');
                    this.showAddFriend = false;
                    this.addFriendForm = {
                        friend_id: '',
                        message: ''
                    };
                } else {
                    window.showNotification(result.message || '发送失败', 'error');
                }
            } catch (error) {
                console.error('发送好友请求失败:', error);
                window.showNotification('发送失败', 'error');
            }
        }
    }
});