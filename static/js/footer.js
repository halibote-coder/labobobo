const footerTemplate = `
<footer class="app-footer">
    <div class="footer-content">
        <div class="footer-left">
            <p>&copy;{{ currentYear }} 四象限任务管理系统 v{{ version }} by 万熙集团 {{ currentUser.name }}</p>
            <p class="footer-links">
                <a href="/about">关于我们</a> |
                <a href="/privacy">隐私政策</a> |
                <a href="/terms">服务条款</a> |
                <a href="/help">帮助中心</a>
            </p>
        </div>
        <div class="footer-right">
            <p>
                <i class="fas fa-envelope"></i> contact@taskmanager.com |
                <i class="fas fa-phone"></i> 400-123-4567
            </p>
            <div class="social-links">
                <a href="#" class="social-link"><i class="fab fa-weixin"></i></a>
                <a href="#" class="social-link"><i class="fab fa-weibo"></i></a>
                <a href="#" class="social-link"><i class="fab fa-github"></i></a>
                <a href="#" class="social-link"><i class="fab fa-twitter"></i></a>
            </div>
        </div>
    </div>
</footer>
`;

/**
 * 底部组件
 */
Vue.component('app-footer', {
    template: footerTemplate,
    props: {
        version: {
            type: String,
            default: '2.0.0'
        },
        currentYear: {
            type: Number,
            default: () => new Date().getFullYear()
        }
    },
    data() {
        return {
            quickLinks: [
                {name: '关于我们', url: '/about'},
                {name: '隐私政策', url: '/privacy'},
                {name: '服务条款', url: '/terms'},
                {name: '帮助中心', url: '/help'}
            ],
            socialLinks: [
                {name: '微信', icon: 'fab fa-weixin', url: '#'},
                {name: '微博', icon: 'fab fa-weibo', url: '#'},
                {name: 'GitHub', icon: 'fab fa-github', url: '#'},
                {name: 'Twitter', icon: 'fab fa-twitter', url: '#'}
            ]
        };
    },
    methods: {
        // 底部链接点击事件
        handleLinkClick(link) {
            console.log('导航到:', link.name, link.url);
            // 这里可以添加路由跳转逻辑
        }
    },
    mounted() {
        //console.log('底部组件已加载');
    }
});