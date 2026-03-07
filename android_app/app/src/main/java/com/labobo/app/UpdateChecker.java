package com.labobo.app;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.os.Handler;
import android.os.Looper;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;

public class UpdateChecker {
    private Context context;
    private UpdateCallback callback;
    private static final String VERSION_URL = "http://mood.lewes.cn/mobile/api/app_version";
    
    public interface UpdateCallback {
        void onUpdateAvailable(String versionName, String updateContent, String downloadUrl, boolean forceUpdate);
        void onNoUpdate();
        void onError(String error);
    }
    
    public UpdateChecker(Context context) {
        this.context = context;
    }
    
    public void checkUpdate(UpdateCallback callback) {
        this.callback = callback;
        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    URL url = new URL(VERSION_URL);
                    HttpURLConnection connection = (HttpURLConnection) url.openConnection();
                    connection.setRequestMethod("GET");
                    connection.setConnectTimeout(5000);
                    connection.setReadTimeout(5000);
                    connection.setUseCaches(false);
                    
                    int responseCode = connection.getResponseCode();
                    if (responseCode == HttpURLConnection.HTTP_OK) {
                        BufferedReader reader = new BufferedReader(
                            new InputStreamReader(connection.getInputStream()));
                        StringBuilder response = new StringBuilder();
                        String line;
                        while ((line = reader.readLine()) != null) {
                            response.append(line);
                        }
                        reader.close();
                        connection.disconnect();
                        
                        parseUpdateResponse(response.toString());
                    } else {
                        notifyError("服务器响应错误: " + responseCode);
                    }
                } catch (Exception e) {
                    notifyError("检查更新失败: " + e.getMessage());
                }
            }
        }).start();
    }
    
    private void parseUpdateResponse(String response) {
        try {
            JSONObject json = new JSONObject(response);
            int latestVersionCode = json.getInt("version_code");
            String latestVersionName = json.getString("version_name");
            String updateContent = json.optString("update_content", "");
            String downloadUrl = json.optString("download_url", "");
            boolean forceUpdate = json.optBoolean("force_update", false);
            
            int currentVersionCode = getCurrentVersionCode();
            
            if (latestVersionCode > currentVersionCode) {
                notifyUpdateAvailable(latestVersionName, updateContent, downloadUrl, forceUpdate);
            } else {
                notifyNoUpdate();
            }
        } catch (Exception e) {
            notifyError("解析版本信息失败: " + e.getMessage());
        }
    }
    
    private int getCurrentVersionCode() {
        try {
            PackageInfo packageInfo = context.getPackageManager()
                .getPackageInfo(context.getPackageName(), 0);
            return packageInfo.versionCode;
        } catch (PackageManager.NameNotFoundException e) {
            return 0;
        }
    }
    
    private String getCurrentVersionName() {
        try {
            PackageInfo packageInfo = context.getPackageManager()
                .getPackageInfo(context.getPackageName(), 0);
            return packageInfo.versionName;
        } catch (PackageManager.NameNotFoundException e) {
            return "1.0";
        }
    }
    
    private void notifyUpdateAvailable(final String versionName, final String updateContent, 
                                       final String downloadUrl, final boolean forceUpdate) {
        new Handler(Looper.getMainLooper()).post(new Runnable() {
            @Override
            public void run() {
                if (callback != null) {
                    callback.onUpdateAvailable(versionName, updateContent, downloadUrl, forceUpdate);
                }
            }
        });
    }
    
    private void notifyNoUpdate() {
        new Handler(Looper.getMainLooper()).post(new Runnable() {
            @Override
            public void run() {
                if (callback != null) {
                    callback.onNoUpdate();
                }
            }
        });
    }
    
    private void notifyError(final String error) {
        new Handler(Looper.getMainLooper()).post(new Runnable() {
            @Override
            public void run() {
                if (callback != null) {
                    callback.onError(error);
                }
            }
        });
    }
}
