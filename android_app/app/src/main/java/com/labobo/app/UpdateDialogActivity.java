package com.labobo.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.TextView;
import androidx.appcompat.app.AppCompatActivity;

public class UpdateDialogActivity extends AppCompatActivity {
    private static final String EXTRA_VERSION_NAME = "version_name";
    private static final String EXTRA_UPDATE_CONTENT = "update_content";
    private static final String EXTRA_DOWNLOAD_URL = "download_url";
    private static final String EXTRA_FORCE_UPDATE = "force_update";
    
    private String downloadUrl;
    private boolean forceUpdate;
    
    public static void start(Context context, String versionName, String updateContent, 
                            String downloadUrl, boolean forceUpdate) {
        Intent intent = new Intent(context, UpdateDialogActivity.class);
        intent.putExtra(EXTRA_VERSION_NAME, versionName);
        intent.putExtra(EXTRA_UPDATE_CONTENT, updateContent);
        intent.putExtra(EXTRA_DOWNLOAD_URL, downloadUrl);
        intent.putExtra(EXTRA_FORCE_UPDATE, forceUpdate);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        context.startActivity(intent);
    }
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_update_dialog);
        
        Intent intent = getIntent();
        String versionName = intent.getStringExtra(EXTRA_VERSION_NAME);
        String updateContent = intent.getStringExtra(EXTRA_UPDATE_CONTENT);
        downloadUrl = intent.getStringExtra(EXTRA_DOWNLOAD_URL);
        forceUpdate = intent.getBooleanExtra(EXTRA_FORCE_UPDATE, false);
        
        TextView tvVersion = findViewById(R.id.tv_version);
        TextView tvContent = findViewById(R.id.tv_content);
        Button btnUpdate = findViewById(R.id.btn_update);
        Button btnLater = findViewById(R.id.btn_later);
        
        tvVersion.setText("新版本: " + versionName);
        tvContent.setText(updateContent);
        
        if (forceUpdate) {
            btnLater.setVisibility(View.GONE);
            setFinishOnTouchOutside(false);
        }
        
        btnUpdate.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                downloadUpdate();
            }
        });
        
        btnLater.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                finish();
            }
        });
    }
    
    private void downloadUpdate() {
        if (downloadUrl != null && !downloadUrl.isEmpty()) {
            try {
                Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(downloadUrl));
                startActivity(intent);
                if (!forceUpdate) {
                    finish();
                }
            } catch (Exception e) {
                e.printStackTrace();
            }
        }
    }
    
    @Override
    public void onBackPressed() {
        if (!forceUpdate) {
            super.onBackPressed();
        }
    }
}
