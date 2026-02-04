/**
 * 独立的消息提醒模块
 * 使用Font Awesome图标：.fa-check-circle（成功）和.fa-exclamation-circle（错误）
 * 支持移动设备适配
 */

// 消息管理器类
class NotificationManager {
    constructor() {
        this.messages = [];
        this.container = null;
        this.confirmContainer = null;
        this.init();
    }

    // 初始化消息容器
    init() {
        // 创建或获取消息容器
        let container = document.querySelector('.notification-container');

        if (!container) {
            container = document.createElement('div');
            container.className = 'notification-container';
            container.style.cssText = `
                position: fixed;
                top: 20px;
                right: 40%;
                z-index: 9999;
                max-width: 350px;
                width: 100%;
            `;
            document.body.appendChild(container);
        }

        this.container = container;

        // 添加必要的CSS样式
        this.addStyles();
    }

    // 添加CSS样式
    addStyles() {
        if (document.getElementById('notification-styles')) return;

        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            .notification {
                background: white;
                border-radius: 10px;
                padding: 16px;
                margin-bottom: 12px;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
                display: flex;
                align-items: center;
                gap: 12px;
                animation: notificationSlideIn 0.3s ease-out;
                border-left: 4px solid;
                min-width: 280px;
                max-width: 350px;
            }

            @keyframes notificationSlideIn {
                from {
                    opacity: 0;
                    transform: translateX(100%);
                }
                to {
                    opacity: 1;
                    transform: translateX(0);
                }
            }

            @keyframes notificationSlideOut {
                from {
                    opacity: 1;
                    transform: translateX(0);
                }
                to {
                    opacity: 0;
                    transform: translateX(100%);
                }
            }

            .notification-icon {
                width: 24px;
                height: 24px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 20px;
                flex-shrink: 0;
            }

            .notification-content {
                flex: 1;
                font-size: 14px;
                color: #333;
                line-height: 1.5;
            }

            .notification-close {
                background: none;
                border: none;
                color: #999;
                cursor: pointer;
                padding: 4px;
                border-radius: 4px;
                transition: all 0.2s;
                width: 24px;
                height: 24px;
                display: flex;
                align-items: center;
                justify-content: center;
                flex-shrink: 0;
            }

            .notification-close:hover {
                background: #f8f9fa;
                color: #333;
            }

            .notification-close i {
                font-size: 14px;
            }

            /* 成功通知 */
            .notification-success {
                border-left-color: #4CAF50;
                background: linear-gradient(135deg, #f8fff8 0%, #fff0f0 0%, #ffffff 100%);
            }

            .notification-success .notification-icon {
                color: #4CAF50;
            }

            /* 错误通知 */
            .notification-error {
                border-left-color: #f44336;
                background: linear-gradient(135deg, #fff8f8 0%, #fff0f0 100%);
            }

            .notification-error .notification-icon {
                color: #f44336;
            }

            /* 警告通知 */
            .notification-warning {
                border-left-color: #ff9800;
                background: linear-gradient(135deg, #fffbf0 0%, #fff8e0 100%);
            }

            .notification-warning .notification-icon {
                color: #ff9800;
            }

            /* 信息通知 */
            .notification-info {
                border-left-color: #2196F3;
                background: linear-gradient(135deg, #f0f8ff 0%, #e0f0ff 100%);
            }

            .notification-info .notification-icon {
                color: #2196F3;
            }

            /* 移动设备适配 */
            @media (max-width: 768px) {
                .notification-container {
                    top: 15px;
                    right: 15px;
                    left: 15px;
                    max-width: none;
                }
                
                .notification {
                    min-width: auto;
                    max-width: 100%;
                    padding: 14px;
                }
                
                .notification-icon {
                    width: 20px;
                    height: 20px;
                    font-size: 18px;
                }
                
                .notification-content {
                    font-size: 13px;
                }
            }

            @media (max-width: 480px) {
                .notification-container {
                    top: 10px;
                    right: 10px;
                    left: 10px;
                }
                
                .notification {
                    padding: 12px;
                    flex-wrap: wrap;
                }
                
                .notification-content {
                    order: 1;
                    flex: 0 0 100%;
                    margin-top: 8px;
                }
                
                .notification-icon {
                    order: 0;
                }
                
                .notification-close {
                    order: 0;
                    margin-left: auto;
                }
            }

            /* 确认对话框样式 */
            .confirm-dialog-overlay {
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: rgba(0, 0, 0, 0.5);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 10000;
                animation: fadeIn 0.2s ease-out;
                backdrop-filter: blur(4px);
            }

            @keyframes fadeIn {
                    from { opacity: 0; }
                    to { opacity: 1; }
                }

            .confirm-dialog {
                background: white;
                border-radius: 12px;
                padding: 24px;
                width: 100%;
                max-width: 400px;
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
                animation: slideUp 0.3s ease-out;
                position: relative;
                border: 1px solid rgba(0, 0, 0, 0.1);
            }

            @keyframes slideUp {
                from {
                    opacity: 0;
                    transform: translateY(20px) scale(0.95);
                }
                to {
                    opacity: 1;
                    transform: translateY(0) scale(1);
                }
            }

            .confirm-header {
                display: flex;
                align-items: center;
                gap: 12px;
                margin-bottom: 20px;
            }

            .confirm-icon {
                font-size: 24px;
                flex-shrink: 0;
            }

            .confirm-icon.warning { color: #ff9800; }
            .confirm-icon.success { color: #4CAF50; }
            .confirm-icon.error { color: #f44336; }
            .confirm-icon.info { color: #2196F3; }

            .confirm-title {
                margin: 0;
                font-size: 18px;
                font-weight: 600;
                color: #333;
                line-height: 1.4;
            }

            .confirm-body {
                margin-bottom: 24px;
            }

            .confirm-message {
                margin: 0;
                font-size: 15px;
                line-height: 1.6;
                color: #666;
                white-space: pre-line;
            }

            .confirm-actions {
                display: flex;
                gap: 12px;
                justify-content: flex-end;
                flex-wrap: wrap;
            }

            .confirm-btn {
                padding: 10px 20px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 500;
                cursor: pointer;
                transition: all 0.2s ease;
                border: 2px solid transparent;
                outline: none;
                min-width: 80px;
                text-align: center;
            }

            .confirm-btn:focus {
                box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
            }

            .confirm-btn-primary {
                background-color: #4CAF50;
                color: white;
                border-color: #4CAF50;
            }

            .confirm-btn-primary:hover {
                background-color: #45a049;
                border-color: #45a049;
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
            }

            .cancel-btn {
                background: transparent;
                color: #666;
                border: 2px solid #e0e0e0;
            }

            .cancel-btn:hover {
                background: #f5f5f5;
                border-color: #d0d0d0;
                transform: translateY(-1px);
            }

            .confirm-close {
                position: absolute;
                top: 16px;
                right: 16px;
                background: none;
                border: none;
                color: #999;
                cursor: pointer;
                width: 32px;
                height: 32px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: all 0.2s;
                font-size: 16px;
                padding: 0;
            }

            .confirm-close:hover {
                background: #f5f5f5;
                color: #666;
            }

            .confirm-close:focus {
                outline: none;
                box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
            }

            /* 移动端适配 */
            .confirm-dialog.mobile {
                max-width: calc(100% - 32px);
                margin: 16px;
                padding: 20px;
                border-radius: 10px;
            }

            .confirm-dialog.mobile .confirm-header {
                flex-direction: column;
                text-align: center;
                gap: 8px;
                margin-bottom: 16px;
            }

            .confirm-dialog.mobile .confirm-icon {
                font-size: 20px;
            }

            .confirm-dialog.mobile .confirm-title {
                font-size: 16px;
            }

            .confirm-dialog.mobile .confirm-message {
                font-size: 14px;
                line-height: 1.5;
            }

            .confirm-dialog.mobile .confirm-actions {
                flex-direction: column;
                gap: 8px;
            }

            .confirm-dialog.mobile .confirm-btn {
                width: 100%;
                padding: 12px;
                font-size: 15px;
            }

            .confirm-dialog.mobile .confirm-close {
                top: 12px;
                right: 12px;
                width: 28px;
                height: 28px;
                font-size: 14px;
            }

            /* 暗色模式支持 */
            @media (prefers-color-scheme: dark) {
                .confirm-dialog {
                    background: #2d2d2d;
                    border-color: #404040;
                }
                
                .confirm-title {
                    color: #f0f0f0;
                }
                
                .confirm-message {
                    color: #b0b0b0;
                }
                
                .cancel-btn {
                    background: #3a3a3a;
                    color: #b0b0b0;
                    border-color: #404040;
                }
                
                .cancel-btn:hover {
                    background: #444;
                    border-color: #555;
                }
                
                .confirm-close {
                    color: #888;
                }
                
                .confirm-close:hover {
                    background: #3a3a3a;
                    color: #b0b0b0;
                }
            }
        `;

        document.head.appendChild(style);
    }

    // 显示通知
    show(message, type = 'info') {
        // 创建消息对象
        const messageObj = {
            id: Date.now() + Math.random(),
            content: message,
            type: type,
            timestamp: new Date()
        };

        // 创建通知元素
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.dataset.id = messageObj.id;
        notification.innerHTML = `
            <div class="notification-icon">
                <i class="fas ${this.getIconByType(type)}"></i>
            </div>
            <div class="notification-content">
                ${message}
            </div>
            <button class="notification-close" title="关闭">
                <i class="fas fa-times"></i>
            </button>
        `;

        // 添加关闭按钮事件
        const closeBtn = notification.querySelector('.notification-close');
        closeBtn.addEventListener('click', () => {
            this.remove(messageObj.id);
        });

        // 添加到容器
        this.container.appendChild(notification);

        // 添加到消息数组
        this.messages.push(messageObj);

        // 限制最大消息数量
        if (this.messages.length > 3) {
            const oldestMessage = this.messages.shift();
            this.remove(oldestMessage.id);
        }

        // 自动移除消息
        setTimeout(() => {
            this.remove(messageObj.id);
        }, 5000);
    }

    // 获取图标类名
    getIconByType(type) {
        const icons = {
            'success': 'fa-check-circle',
            'error': 'fa-exclamation-circle',
            'warning': 'fa-exclamation-triangle',
            'info': 'fa-info-circle'
        };
        return icons[type] || 'fa-info-circle';
    }

    // 移除通知
    remove(messageId) {
        const notification = this.container.querySelector(`[data-id="${messageId}"]`);
        if (notification) {
            notification.style.animation = 'notificationSlideOut 0.3s ease-out';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }

        // 从消息数组中移除
        this.messages = this.messages.filter(msg => msg.id !== messageId);
    }

    // 清空所有通知
    clearAll() {
        const notifications = this.container.querySelectorAll('.notification');
        notifications.forEach(notification => {
            notification.style.animation = 'notificationSlideOut 0.3s ease-out';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        });
        this.messages = [];
    }

    // 显示确认对话框
    confirm(options) {
        return new Promise((resolve) => {
            const {
                message = '',
                title = '提示',
                confirmText = '确认',
                cancelText = '取消',
                confirmColor = '#4CAF50',
                cancelColor = '#666',
                iconType = 'info',
                showCancelButton = true,
                showCloseButton = true,
                showIcon = true
            } = typeof options === 'string' ? { message: options } : options;

            // 创建对话框容器
            let dialogContainer = document.querySelector('.confirm-dialog-container');
            if (!dialogContainer) {
                dialogContainer = document.createElement('div');
                dialogContainer.className = 'confirm-dialog-container';
                document.body.appendChild(dialogContainer);
            }

            // 检查是否为移动设备
            const isMobile = window.innerWidth <= 768;

            // 获取图标类名
            const getIconClass = () => {
                const icons = {
                    info: 'fas fa-info-circle',
                    warning: 'fas fa-exclamation-triangle',
                    success: 'fas fa-check-circle',
                    error: 'fas fa-exclamation-circle'
                };
                return icons[iconType] || icons.info;
            };

            // 创建对话框
            const dialogOverlay = document.createElement('div');
            dialogOverlay.className = 'confirm-dialog-overlay';
            dialogOverlay.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: rgba(0, 0, 0, 0.5);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 10000;
                animation: fadeIn 0.2s ease-out;
                backdrop-filter: blur(4px);
            `;

            const dialog = document.createElement('div');
            dialog.className = `confirm-dialog ${isMobile ? 'mobile' : ''}`;

            dialog.innerHTML = `
                ${title ? `
                <div class="confirm-header">
                    ${showIcon ? `<i class="${getIconClass()} confirm-icon"></i>` : ''}
                    <h3 class="confirm-title">${title}</h3>
                </div>
                ` : ''}
                
                <div class="confirm-body">
                    <p class="confirm-message">${message}</p>
                </div>
                
                <div class="confirm-actions">
                    ${showCancelButton ? `
                    <button class="confirm-btn cancel-btn" style="color: ${cancelColor};">
                        ${cancelText}
                    </button>
                    ` : ''}
                    <button class="confirm-btn confirm-btn-primary" style="background-color: ${confirmColor}; border-color: ${confirmColor};">
                        ${confirmText}
                    </button>
                </div>
                
                ${showCloseButton ? `
                <button class="confirm-close">
                    <i class="fas fa-times"></i>
                </button>
                ` : ''}
            `;

            dialogOverlay.appendChild(dialog);
            dialogContainer.appendChild(dialogOverlay);

            // 添加事件监听
            const handleConfirm = () => {
                cleanup();
                resolve(true);
            };

            const handleCancel = () => {
                cleanup();
                resolve(false);
            };

            const handleKeydown = (e) => {
                if (e.key === 'Escape') {
                    handleCancel();
                } else if (e.key === 'Enter') {
                    handleConfirm();
                }
            };

            const handleBackgroundClick = (e) => {
                if (e.target === dialogOverlay) {
                    handleCancel();
                }
            };

            const cleanup = () => {
                dialog.style.animation = 'slideUp 0.3s ease-out reverse';
                dialogOverlay.style.animation = 'fadeIn 0.2s ease-out reverse';

                setTimeout(() => {
                    dialogOverlay.remove();
                }, 300);

                document.removeEventListener('keydown', handleKeydown);
                dialogOverlay.removeEventListener('click', handleBackgroundClick);
            };

            // 添加事件监听器
            const confirmBtn = dialog.querySelector('.confirm-btn-primary');
            const cancelBtn = dialog.querySelector('.cancel-btn');
            const closeBtn = dialog.querySelector('.confirm-close');

            confirmBtn.addEventListener('click', handleConfirm);
            if (cancelBtn) cancelBtn.addEventListener('click', handleCancel);
            if (closeBtn) closeBtn.addEventListener('click', handleCancel);
            document.addEventListener('keydown', handleKeydown);
            dialogOverlay.addEventListener('click', handleBackgroundClick);
        });
    }
}

// 创建全局实例
window.Notification = new NotificationManager();

// 简化调用方法
window.showNotification = function (message, type = 'info') {
    window.Notification.show(message, type);
};

// 确认对话框快捷方法
window.confirmDialog = function (options) {
    return window.Notification.confirm(options);
};