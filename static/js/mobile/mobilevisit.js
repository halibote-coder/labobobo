new Vue({
    el: '#mobileVisitApp',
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
        friendStatus: 'none',
        isFriend: false,

        showImagePreview: false,
        showMessageModal: false,
        previewImages: [],
        currentImageIndex: 0,

        messageForm: {
            content: ''
        }
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/auth/signup';
            return;
        }

        const urlParams = new URLSearchParams(window.location.search);
        this.userId = parseInt(urlParams.get('userid'));

        if (!this.userId) {
            window.location.href = '/mobile/mood/index';
            return;
        }

        this.loadUserProfile();
        window.addEventListener('scroll', this.handleScroll);
    },
    beforeDestroy() {
        window.removeEventListener('scroll', this.handleScroll);
    },
    methods: {
        async loadUserProfile() {
            this.loading = true;
            try {
                const [userResponse, moodsResponse] = await Promise.all([
                    fetch(`/mobile/user/listuser/${this.userId}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/mobile/mood/list?userid=${this.userId}&page=1&pageSize=10`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    })
                ]);

                const userResult = await userResponse.json();
                const moodsResult = await moodsResponse.json();

                if (userResult.code === 0) {
                    this.user = userResult.data;
                    console.log('用户数据:', this.user);
                    this.stats = {
                        moods_count: userResult.data.moods_count || 0,
                        followers_count: userResult.data.followers_count || 0,
                        following_count: userResult.data.following_count || 0
                    };
                    this.isFollowing = userResult.data.is_following || false;
                    this.friendStatus = userResult.data.friend_status || 'none';
                    this.isFriend = userResult.data.is_friend || false;
                }

                if (moodsResult.code === 0) {
                    this.moods = moodsResult.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: '',
                        loadingComments: false
                    }));
                    this.hasMore = moodsResult.data.has_more;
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
            try {
                const url = this.isFollowing ? `/mobile/user/unfollow/${this.userId}` : `/mobile/user/follow/${this.userId}`;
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

        async sendFriendRequest() {
            try {
                const response = await fetch('/mobile/friends/insertfriendrequest', {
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
                    this.friendStatus = 'pending';
                    window.showNotification('好友请求已发送', 'success');
                } else {
                    window.showNotification(result.message || '发送失败', 'error');
                }
            } catch (error) {
                console.error('发送好友请求失败:', error);
                window.showNotification('发送失败', 'error');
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
            if (mood.showComments) {
                this.loadComments(mood);
            }
        },

        async loadComments(mood) {
            try {
                this.$set(mood, 'loadingComments', true);
                const response = await fetch(`/mobile/mood/comments/${mood.id}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.$set(mood, 'comments', result.data.comments || []);
                    this.$set(mood, 'comments_count', result.data.comments_count || result.data.total || 0);
                }
            } catch (error) {
                console.error('加载评论失败:', error);
                window.showNotification('加载评论失败', 'error');
            } finally {
                this.$set(mood, 'loadingComments', false);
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

        async sendMessage() {
            if (!this.messageForm.content.trim()) {
                window.showNotification('请输入消息内容', 'error');
                return;
            }

            try {
                const response = await fetch('/mobile/messages/insertmessage', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        receiver_id: this.userId,
                        content: this.messageForm.content
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    window.showNotification('发送成功', 'success');
                    this.messageForm.content = '';
                    this.showMessageModal = false;
                } else {
                    window.showNotification(result.message || '发送失败', 'error');
                }
            } catch (error) {
                console.error('发送私信失败:', error);
                window.showNotification('发送失败', 'error');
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
                        newComment: '',
                        loadingComments: false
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
        }
    }
});