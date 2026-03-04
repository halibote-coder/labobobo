package com.labobo.app;

import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.text.TextUtils;
import android.view.View;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;

public class SettingsActivity extends AppCompatActivity {
    private EditText etServerUrl;
    private EditText etServerPort;
    private CheckBox cbUseHttps;
    private Button btnSave;
    private Button btnReset;
    private Button btnTestConnection;
    
    private AppConfig appConfig;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_settings);
        
        appConfig = new AppConfig(this);
        
        initViews();
        loadCurrentConfig();
        setupListeners();
    }
    
    private void initViews() {
        etServerUrl = findViewById(R.id.et_server_url);
        etServerPort = findViewById(R.id.et_server_port);
        cbUseHttps = findViewById(R.id.cb_use_https);
        btnSave = findViewById(R.id.btn_save);
        btnReset = findViewById(R.id.btn_reset);
        btnTestConnection = findViewById(R.id.btn_test_connection);
    }
    
    private void loadCurrentConfig() {
        etServerUrl.setText(appConfig.getServerUrl());
        etServerPort.setText(appConfig.getServerPort());
        cbUseHttps.setChecked(appConfig.useHttps());
    }
    
    private void setupListeners() {
        btnSave.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                saveConfig();
            }
        });
        
        btnReset.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                resetConfig();
            }
        });
        
        btnTestConnection.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                testConnection();
            }
        });
    }
    
    private void saveConfig() {
        String serverUrl = etServerUrl.getText().toString().trim();
        String serverPort = etServerPort.getText().toString().trim();
        boolean useHttps = cbUseHttps.isChecked();
        
        if (TextUtils.isEmpty(serverUrl)) {
            Toast.makeText(this, "服务器地址不能为空", Toast.LENGTH_SHORT).show();
            return;
        }
        
        if (TextUtils.isEmpty(serverPort)) {
            Toast.makeText(this, "端口号不能为空", Toast.LENGTH_SHORT).show();
            return;
        }
        
        try {
            int port = Integer.parseInt(serverPort);
            if (port < 1 || port > 65535) {
                Toast.makeText(this, "端口号必须在 1-65535 之间", Toast.LENGTH_SHORT).show();
                return;
            }
        } catch (NumberFormatException e) {
            Toast.makeText(this, "端口号必须是数字", Toast.LENGTH_SHORT).show();
            return;
        }
        
        appConfig.setServerUrl(serverUrl);
        appConfig.setServerPort(serverPort);
        appConfig.setUseHttps(useHttps);
        
        Toast.makeText(this, "配置已保存", Toast.LENGTH_SHORT).show();
        
        Intent resultIntent = new Intent();
        setResult(RESULT_OK, resultIntent);
        finish();
    }
    
    private void resetConfig() {
        appConfig.resetToDefaults();
        loadCurrentConfig();
        Toast.makeText(this, "配置已重置为默认值", Toast.LENGTH_SHORT).show();
    }
    
    private void testConnection() {
        String serverUrl = etServerUrl.getText().toString().trim();
        String serverPort = etServerPort.getText().toString().trim();
        boolean useHttps = cbUseHttps.isChecked();
        
        if (TextUtils.isEmpty(serverUrl) || TextUtils.isEmpty(serverPort)) {
            Toast.makeText(this, "请先填写服务器地址和端口号", Toast.LENGTH_SHORT).show();
            return;
        }
        
        String protocol = useHttps ? "https" : "http";
        String fullUrl = protocol + "://" + serverUrl + ":" + serverPort;
        
        Toast.makeText(this, "测试连接: " + fullUrl, Toast.LENGTH_SHORT).show();
        
        new ConnectionTestTask(this).execute(fullUrl);
    }
    
    public static void start(Context context) {
        Intent intent = new Intent(context, SettingsActivity.class);
        context.startActivity(intent);
    }
}
