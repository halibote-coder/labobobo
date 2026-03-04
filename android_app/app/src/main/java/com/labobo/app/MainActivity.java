package com.labobo.app;

import android.os.Bundle;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebChromeClient;
import android.view.Menu;
import android.view.MenuItem;
import androidx.appcompat.app.AppCompatActivity;

public class MainActivity extends AppCompatActivity {
    private WebView webView;
    private AppConfig appConfig;
    private UpdateChecker updateChecker;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        appConfig = new AppConfig(this);
        webView = findViewById(R.id.webview);
        updateChecker = new UpdateChecker(this);
        
        setupWebView();
        loadServerUrl();
        checkForUpdate();
    }
    
    private void checkForUpdate() {
        updateChecker.checkUpdate(new UpdateChecker.UpdateCallback() {
            @Override
            public void onUpdateAvailable(String versionName, String updateContent, String downloadUrl, boolean forceUpdate) {
                UpdateDialogActivity.start(MainActivity.this, versionName, updateContent, downloadUrl, forceUpdate);
            }
            
            @Override
            public void onNoUpdate() {
            }
            
            @Override
            public void onError(String error) {
            }
        });
    }
    
    private void setupWebView() {
        WebSettings webSettings = webView.getSettings();
        webSettings.setJavaScriptEnabled(true);
        webSettings.setDomStorageEnabled(true);
        webSettings.setAllowFileAccess(true);
        webSettings.setAllowContentAccess(true);
        webSettings.setDatabaseEnabled(true);
        webSettings.setCacheMode(WebSettings.LOAD_DEFAULT);
        webSettings.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        
        // 增强localStorage持久化配置
        // 注意：setAppCacheEnabled和setAppCachePath在新版本Android中已废弃
        // webSettings.setAppCacheEnabled(true);
        // webSettings.setAppCachePath(getCacheDir().getAbsolutePath());
        // webSettings.setDatabasePath(getDir("database", MODE_PRIVATE).getPath());
        // webSettings.setGeolocationEnabled(true);
        // webSettings.setGeolocationDatabasePath(getFilesDir().getPath());
        
        webSettings.setJavaScriptCanOpenWindowsAutomatically(true);
        webSettings.setSupportMultipleWindows(true);
        webSettings.setLoadWithOverviewMode(true);
        webSettings.setUseWideViewPort(true);
        webSettings.setSupportZoom(true);
        webSettings.setBuiltInZoomControls(true);
        webSettings.setDisplayZoomControls(false);
        webSettings.setBlockNetworkImage(false);
        webSettings.setBlockNetworkLoads(false);
        webSettings.setLoadsImagesAutomatically(true);
        
        webView.setWebChromeClient(new WebChromeClient());
        
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                view.loadUrl(url);
                return true;
            }
            
            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
            }
        });
    }
    
    private void loadServerUrl() {
        String serverUrl = appConfig.getFullServerUrl();
        String currentUrl = webView.getUrl();
        
        // 如果当前没有加载页面或者页面是登录页面，则加载登录页面
        if (currentUrl == null || currentUrl.isEmpty() || currentUrl.contains("/auth/signup")) {
            String loginUrl = serverUrl + "/mobile/auth/signup";
            webView.loadUrl(loginUrl);
        } else {
            // 保持当前页面状态，不重新加载
            webView.reload();
        }
    }
    
    @Override
    public boolean onCreateOptionsMenu(Menu menu) {
        getMenuInflater().inflate(R.menu.main_menu, menu);
        return true;
    }
    
    @Override
    public boolean onOptionsItemSelected(MenuItem item) {
        int id = item.getItemId();
        
        if (id == R.id.action_refresh) {
            // 刷新当前页面，而不是跳转到登录页面
            webView.reload();
            return true;
        }
        
        return super.onOptionsItemSelected(item);
    }

    @Override
    public void onBackPressed() {
        if (webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        // 应用恢复时，保持当前页面状态，不重新加载登录页面
        String currentUrl = webView.getUrl();
        if (currentUrl != null && !currentUrl.isEmpty() && !currentUrl.contains("/auth/signup")) {
            // 如果当前页面不是登录页面，保持当前页面状态
            webView.reload();
        }
    }
}
