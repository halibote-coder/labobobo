package com.labobo.app;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.Properties;
import java.io.InputStream;
import java.io.IOException;

public class AppConfig {
    private static final String PREFS_NAME = "LaboboPrefs";
    private static final String KEY_SERVER_URL = "mood.lewes.cn";
    private static final String KEY_SERVER_PORT = "";
    private static final String KEY_USE_HTTPS = "use_https";
    private static final String KEY_TIMEOUT = "timeout";
    
    private Context context;
    private SharedPreferences prefs;
    
    public AppConfig(Context context) {
        this.context = context;
        this.prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
        loadDefaultConfig();
    }
    
    private void loadDefaultConfig() {
        if (!prefs.contains(KEY_SERVER_URL)) {
            SharedPreferences.Editor editor = prefs.edit();
            editor.putString(KEY_SERVER_URL, "mood.lewes.cn");
            editor.putString(KEY_SERVER_PORT, "");
            editor.putBoolean(KEY_USE_HTTPS, false);
            editor.putInt(KEY_TIMEOUT, 30000);
            editor.apply();
        }
    }
    
    public String getServerUrl() {
        return prefs.getString(KEY_SERVER_URL, "10.0.2.2");
    }
    
    public void setServerUrl(String url) {
        prefs.edit().putString(KEY_SERVER_URL, url).apply();
    }
    
    public String getServerPort() {
        return prefs.getString(KEY_SERVER_PORT, "5000");
    }
    
    public void setServerPort(String port) {
        prefs.edit().putString(KEY_SERVER_PORT, port).apply();
    }
    
    public boolean useHttps() {
        return prefs.getBoolean(KEY_USE_HTTPS, false);
    }
    
    public void setUseHttps(boolean useHttps) {
        prefs.edit().putBoolean(KEY_USE_HTTPS, useHttps).apply();
    }
    
    public int getTimeout() {
        return prefs.getInt(KEY_TIMEOUT, 30000);
    }
    
    public void setTimeout(int timeout) {
        prefs.edit().putInt(KEY_TIMEOUT, timeout).apply();
    }
    
    public String getFullServerUrl() {
        String protocol = useHttps() ? "https" : "http";
        String port = getServerPort();
        if (port == null || port.isEmpty()) {
            return protocol + "://" + getServerUrl();
        }
        return protocol + "://" + getServerUrl() + ":" + port;
    }
    
    public void resetToDefaults() {
        SharedPreferences.Editor editor = prefs.edit();
        editor.putString(KEY_SERVER_URL, "mood.lewes.cn");
        editor.putString(KEY_SERVER_PORT, "");
        editor.putBoolean(KEY_USE_HTTPS, false);
        editor.putInt(KEY_TIMEOUT, 30000);
        editor.apply();
    }
}
