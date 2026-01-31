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
}

// 创建全局实例
window.Notification = new NotificationManager();

// 简化调用方法
window.showNotification = function (message, type = 'info') {
    window.Notification.show(message, type);
};