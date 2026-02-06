new Vue({
    el: '#mobileFriendsApp',
    data: {
        currentUser: authInfo ? authInfo.user : null,
        token: authInfo ? authInfo.token : null,

        friends: [],
        loading: false,

        showAddFriend: false,
        addFriendForm: {
            friend_id: '',
            message: ''
        }
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/mood/mobile/auth';
            return;
        }
        this.loadFriends();
    },
    methods: {
        goBack() {
            window.location.href = '/mood/mobile';
        },

        async loadFriends() {
            this.loading = true;
            try {
                const response = await fetch('/friends/list', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.friends = result.data || [];
                }
            } catch (error) {
                console.error('加载好友失败:', error);
                window.showNotification('加载好友失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        visitUser(userId) {
            window.location.href = `/mobile/visit?userid=${userId}`;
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
                const response = await fetch('/friends/request', {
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