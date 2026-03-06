new Vue({
    el: '#mobileSplashApp',
    data: {
        images: [
            '/static/images/splash/splash1.jpeg',
            '/static/images/splash/splash2.jpeg',
            '/static/images/splash/splash3.jpeg'
        ],
        currentIndex: 0,
        countdown: 3,
        showSkipButton: false,
        timer: null,
        countdownTimer: null,
        imageTimer: null
    },
    computed: {
        currentImage() {
            return this.images[this.currentIndex];
        }
    },
    mounted() {
        this.startSplash();
    },
    beforeDestroy() {
        this.clearTimers();
    },
    methods: {
        startSplash() {
            this.loadImages();
            
            setTimeout(() => {
                this.showSkipButton = true;
                this.startCountdown();
                this.startImageRotation();
            }, 500);
        },
        
        loadImages() {
            this.images.forEach(src => {
                const img = new Image();
                img.src = src;
            });
        },
        
        startImageRotation() {
            this.imageTimer = setInterval(() => {
                this.currentIndex = (this.currentIndex + 1) % this.images.length;
            }, 1000);
        },
        
        startCountdown() {
            this.countdownTimer = setInterval(() => {
                this.countdown--;
                
                if (this.countdown <= 0) {
                    this.skipSplash();
                }
            }, 1000);
        },
        
        skipSplash() {
            this.clearTimers();
            
            const redirectUrl = new URLSearchParams(window.location.search).get('redirect') || '/mobile/mood/index';
            const token = localStorage.getItem('token');
            
            if (token) {
                window.location.href = redirectUrl + '?token=' + token;
            } else {
                window.location.href = '/mobile/auth/signup?redirect=' + encodeURIComponent(redirectUrl);
            }
        },
        
        clearTimers() {
            if (this.timer) {
                clearInterval(this.timer);
                this.timer = null;
            }
            if (this.countdownTimer) {
                clearInterval(this.countdownTimer);
                this.countdownTimer = null;
            }
            if (this.imageTimer) {
                clearInterval(this.imageTimer);
                this.imageTimer = null;
            }
        }
    }
});
