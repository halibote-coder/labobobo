new Vue({
    el: '#mobileUserProfileApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        userId: null,
        user: {},
        stats: {
            moods_count: 0,
            followers_count: 0,
            following_count: 0
        },
        moods: [],
        loading: false,
        loadingMore: false,
        hasMore: false,
        currentPage: 1,
        isFollowing: false,
        isCurrentUser: false,
        friendStatus: {
            is_friend: false,
            status: 'none'
        },

        unreadMessageCount: 0,

        showImagePreview: false,
        showAvatarUpload: false,
        previewImages: [],
        currentImageIndex: 0,

        selectedAvatarFile: null,
        avatarPreview: null,
        uploading: false
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/auth/signup';
            return;
        }

        const urlParams = new URLSearchParams(window.location.search);
        this.userId = parseInt(urlParams.get('userid'));

        if (!this.userId) {
            this.userId = this.currentUser.id;
        }

        this.isCurrentUser = this.userId === this.currentUser.id;
        this.loadUserProfile();
        this.loadUnreadMessageCount();
        window.addEventListener('scroll', this.handleScroll);
    },
    beforeDestroy() {
        window.removeEventListener('scroll', this.handleScroll);
    },
    methods: {
        async loadUserProfile() {
            this.loading = true;
            try {
                const [userResponse, moodsResponse, friendStatusResponse] = await Promise.all([
                    fetch(`/mobile/user/listuser/${this.userId}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/mobile/mood/listmood?userid=${this.userId}&page=1&pageSize=10`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    !this.isCurrentUser ? fetch(`/friends/listfriendstatus/${this.userId}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }) : Promise.resolve({ json: () => ({ code: 0, data: { status: 'self', is_friend: true } }) })
                ]);

                const userResult = await userResponse.json();
                const moodsResult = await moodsResponse.json();
                const friendStatusResult = await friendStatusResponse.json();

                if (userResult.code === 0) {
                    this.user = userResult.data;
                    this.stats = {
                        moods_count: userResult.data.moods_count || 0,
                        followers_count: userResult.data.followers_count || 0,
                        following_count: userResult.data.following_count || 0
                    };
                    this.isFollowing = userResult.data.is_following || false;
                }

                if (friendStatusResult.code === 0) {
                    this.friendStatus = {
                        is_friend: friendStatusResult.data.is_friend || false,
                        status: friendStatusResult.data.status || 'none'
                    };
                }

                if (moodsResult.code === 0) {
                    this.moods = moodsResult.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                    this.hasMore = moodsResult.data.has_more;
                    
                    for (const mood of this.moods) {
                        try {
                            await fetch(`/mobile/mood/insertviews/${mood.id}`, {
                                method: 'POST',
                                headers: {
                                    'Authorization': `Bearer ${this.token}`
                                }
                            });
                        } catch (error) {
                            console.error('增加浏览数失败:', error);
                        }
                    }
                }
            } catch (error) {
                console.error('加载用户信息失败:', error);
                window.showNotification('加载用户信息失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        goBack() {
            window.location.href = '/mobile/mood/index';
        },

        async toggleFollow() {
            if (this.isCurrentUser) return;

            try {
                const url = this.isFollowing ? `/mobile/user/deletefollow/${this.userId}` : `/mobile/user/insertfollow/${this.userId}`;
                const method = this.isFollowing ? 'DELETE' : 'POST';

                const response = await fetch(url, {
                    method: method,
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.isFollowing = !this.isFollowing;
                    if (this.isFollowing) {
                        this.stats.followers_count++;
                    } else {
                        this.stats.followers_count--;
                    }
                    window.showNotification(this.isFollowing ? '关注成功' : '已取消关注', 'success');
                } else {
                    window.showNotification(result.message || '操作失败', 'error');
                }
            } catch (error) {
                console.error('关注操作失败:', error);
                window.showNotification('操作失败', 'error');
            }
        },

        formatTime(timeString) {
            if (!timeString) return '';
            const date = new Date(timeString);
            const now = new Date();
            const diff = now - date;

            const minute = 60 * 1000;
            const hour = 60 * minute;
            const day = 24 * hour;

            if (diff < minute) {
                return '刚刚';
            } else if (diff < hour) {
                return `${Math.floor(diff / minute)}分钟前`;
            } else if (diff < day) {
                return `${Math.floor(diff / hour)}小时前`;
            } else if (diff < 7 * day) {
                return `${Math.floor(diff / day)}天前`;
            } else {
                return date.toLocaleDateString('zh-CN');
            }
        },

        async toggleLike(mood) {
            try {
                const url = mood.is_liked ? `/mobile/mood/deletelike/${mood.id}` : `/mobile/mood/insertlike/${mood.id}`;
                const method = mood.is_liked ? 'DELETE' : 'POST';

                const response = await fetch(url, {
                    method: method,
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    mood.is_liked = !mood.is_liked;
                    mood.likes_count = mood.is_liked ? (mood.likes_count || 0) + 1 : Math.max(0, (mood.likes_count || 0) - 1);
                } else {
                    window.showNotification(result.message || '操作失败', 'error');
                }
            } catch (error) {
                console.error('点赞失败:', error);
                window.showNotification('操作失败', 'error');
            }
        },

        showComments(mood) {
            mood.showComments = !mood.showComments;
            if (mood.showComments && (!mood.comments || mood.comments.length === 0)) {
                this.loadComments(mood);
            }
        },

        async loadComments(mood) {
            try {
                const response = await fetch(`/mobile/mood/comments/${mood.id}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    mood.comments = result.data.comments || [];
                }
            } catch (error) {
                console.error('加载评论失败:', error);
            }
        },

        async addComment(mood) {
            if (!mood.newComment.trim()) {
                return;
            }

            try {
                const response = await fetch(`/mobile/mood/comment/${mood.id}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        content: mood.newComment
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    mood.newComment = '';
                    mood.comments_count = (mood.comments_count || 0) + 1;
                    await this.loadComments(mood);
                    window.showNotification('评论成功', 'success');
                } else {
                    window.showNotification(result.message || '评论失败', 'error');
                }
            } catch (error) {
                console.error('评论失败:', error);
                window.showNotification('评论失败', 'error');
            }
        },

        previewImage(images, index) {
            this.previewImages = images;
            this.currentImageIndex = index;
            this.showImagePreview = true;
        },

        closeImagePreview() {
            this.showImagePreview = false;
        },

        prevImage() {
            if (this.currentImageIndex > 0) {
                this.currentImageIndex--;
            }
        },

        nextImage() {
            if (this.currentImageIndex < this.previewImages.length - 1) {
                this.currentImageIndex++;
            }
        },

        handleAvatarUpload(event) {
            const file = event.target.files[0];
            if (!file) return;

            if (!file.type.startsWith('image/')) {
                window.showNotification('请选择图片文件', 'error');
                return;
            }

            if (file.size > 5 * 1024 * 1024) {
                window.showNotification('图片大小不能超过5MB', 'error');
                return;
            }

            this.selectedAvatarFile = file;
            const reader = new FileReader();
            reader.onload = (e) => {
                this.avatarPreview = e.target.result;
            };
            reader.readAsDataURL(file);
        },

        async uploadAvatar() {
            if (!this.selectedAvatarFile) {
                window.showNotification('请选择图片', 'error');
                return;
            }

            this.uploading = true;
            try {
                const formData = new FormData();
                formData.append('avatar', this.selectedAvatarFile);

                const response = await fetch('/mobile/user/insertavatar', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: formData
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.user.avatar = result.data.url;
                    this.currentUser.avatar = result.data.url;
                    localStorage.setItem('user', JSON.stringify(this.currentUser));
                    window.showNotification('头像上传成功', 'success');
                    this.showAvatarUpload = false;
                    this.selectedAvatarFile = null;
                    this.avatarPreview = null;
                } else {
                    window.showNotification(result.message || '上传失败', 'error');
                }
            } catch (error) {
                console.error('上传头像失败:', error);
                window.showNotification('上传失败', 'error');
            } finally {
                this.uploading = false;
            }
        },

        async loadMore() {
            if (this.loadingMore || !this.hasMore) return;

            this.loadingMore = true;
            try {
                const response = await fetch(`/mobile/mood/list?userid=${this.userId}&page=${this.currentPage + 1}&pageSize=10`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    const newMoods = result.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                    this.moods = [...this.moods, ...newMoods];
                    this.hasMore = result.data.has_more;
                    this.currentPage++;
                }
            } catch (error) {
                console.error('加载更多失败:', error);
                window.showNotification('加载更多失败', 'error');
            } finally {
                this.loadingMore = false;
            }
        },

        handleScroll() {
            const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
            const windowHeight = window.innerHeight;
            const documentHeight = document.documentElement.scrollHeight;

            if (scrollTop + windowHeight >= documentHeight - 200 && !this.loading && !this.loadingMore && this.hasMore) {
                this.loadMore();
            }
        },

        async loadUnreadMessageCount() {
            try {
                const response = await fetch('/mobile/messages/unread', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                const result = await response.json();
                if (result.code === 0) {
                    this.unreadMessageCount = result.data.unread_count;
                }
            } catch (error) {
                console.error('加载未读消息数量失败:', error);
            }
        },

        goToMessages() {
            window.location.href = '/mobile/messages/index';
        },

        goToServices() {
            const token = localStorage.getItem('token');
            window.location.href = `/mobile/services/?token=${token}`;
        },

        goToPayment() {
            const token = localStorage.getItem('token');
            window.location.href = `/mobile/payment/pay?token=${token}`;
        },

        getFriendButtonText() {
            if (this.isCurrentUser) return '自己';
            if (this.friendStatus.is_friend) return '已是好友';
            if (this.friendStatus.status === 'pending') return '等待验证';
            return '加好友';
        },

        getFriendButtonIcon() {
            if (this.isCurrentUser) return 'fas fa-user';
            if (this.friendStatus.is_friend) return 'fas fa-check-circle';
            if (this.friendStatus.status === 'pending') return 'fas fa-clock';
            return 'fas fa-user-plus';
        },

        getFriendButtonClass() {
            if (this.isCurrentUser) return 'disabled';
            if (this.friendStatus.is_friend) return 'friend';
            if (this.friendStatus.status === 'pending') return 'pending';
            return 'add';
        },

        async handleFriendAction() {
            if (this.isCurrentUser) {
                window.showNotification('这是您自己的主页', 'info');
                return;
            }

            if (this.friendStatus.is_friend) {
                window.showNotification('你们已经是好友了', 'info');
                return;
            }

            if (this.friendStatus.status === 'pending') {
                window.showNotification('好友请求已发送，等待对方验证', 'info');
                return;
            }

            await this.sendFriendRequest();
        },

        async sendFriendRequest() {
            try {
                const response = await fetch('/friends/insertfriendrequest', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        friend_id: this.userId,
                        message: ''
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.friendStatus.status = 'pending';
                    window.showNotification('好友请求已发送', 'success');
                } else {
                    window.showNotification(result.message || '发送失败', 'error');
                }
            } catch (error) {
                console.error('发送好友请求失败:', error);
                window.showNotification('发送失败', 'error');
            }
        },

        async logout() {
            const confirmed = await window.confirmDialog('确定要退出登录吗？');
            if (confirmed) {
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                window.location.href = '/mobile/auth/signup';
            }
        }
    }
});