new Vue({
    el: '#mobileFriendsApp',
    data: {
        currentUser: authInfo ? authInfo.user : null,
        token: authInfo ? authInfo.token : null,

        friends: [],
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
            window.location.href = '/mobileauth/auth';
            return;
        }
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
            window.location.href = '/mobilemood/index';
        },

        async loadFriends() {
            this.loading = true;
            this.currentPage = 1;
            try {
                const response = await fetch(`/mobilefriends/list?page=${this.currentPage}&pageSize=${this.pageSize}`, {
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
                const response = await fetch(`/mobilefriends/list?page=${this.currentPage}&pageSize=${this.pageSize}`, {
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
            window.location.href = `/mobileuser/visit?userid=${userId}`;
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
                const response = await fetch('/mobilefriends/request', {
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