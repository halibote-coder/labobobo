new Vue({
    el: '#mobilePublishApp',
    data: {
        currentUser: authInfo ? authInfo.user : null,
        token: authInfo ? authInfo.token : null,

        publishForm: {
            content: '',
            location: '',
            visibility: 'public',
            images: []
        },

        loading: false
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/mobileauth/auth';
            return;
        }
    },
    methods: {
        goBack() {
            window.location.href = '/mobilemood/index';
        },

        async handleImageUpload(event) {
            const files = Array.from(event.target.files);
            if (files.length === 0) return;

            if (this.publishForm.images.length + files.length > 9) {
                window.showNotification('最多上传9张图片', 'error');
                return;
            }

            for (const file of files) {
                if (!file.type.startsWith('image/')) {
                    window.showNotification('请选择图片文件', 'error');
                    continue;
                }

                if (file.size > 5 * 1024 * 1024) {
                    window.showNotification('图片大小不能超过5MB', 'error');
                    continue;
                }

                try {
                    const formData = new FormData();
                    formData.append('images', file);

                    const response = await fetch('/mobilemood/upload/images', {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        },
                        body: formData
                    });

                    const result = await response.json();
                    if (result.code === 0 && result.data && result.data.urls) {
                        this.publishForm.images.push(...result.data.urls);
                    } else {
                        window.showNotification('图片上传失败', 'error');
                    }
                } catch (error) {
                    console.error('图片上传失败:', error);
                    window.showNotification('图片上传失败', 'error');
                }
            }
        },

        removeImage(index) {
            this.publishForm.images.splice(index, 1);
        },

        async publishMood() {
            if (!this.publishForm.content.trim()) {
                window.showNotification('请输入动态内容', 'error');
                return;
            }

            this.loading = true;
            try {
                const formData = new FormData();
                formData.append('content', this.publishForm.content);
                formData.append('visibility', this.publishForm.visibility || 'public');
                if (this.publishForm.location) {
                    formData.append('location', this.publishForm.location);
                }
                if (this.publishForm.images && this.publishForm.images.length > 0) {
                    formData.append('uploaded_images', JSON.stringify(this.publishForm.images));
                }

                const response = await fetch('/mobilemood/insertmood', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: formData
                });

                const result = await response.json();
                if (result.code === 0) {
                    window.showNotification('发布成功', 'success');
                    window.location.href = '/mobile';
                } else {
                    window.showNotification(result.message || '发布失败', 'error');
                }
            } catch (error) {
                console.error('发布动态失败:', error);
                window.showNotification('发布失败', 'error');
            } finally {
                this.loading = false;
            }
        }
    }
});