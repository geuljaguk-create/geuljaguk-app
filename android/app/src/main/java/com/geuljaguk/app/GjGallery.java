package com.geuljaguk.app;

import android.content.ContentResolver;
import android.content.ContentValues;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.OutputStream;

/** v11.199: 명언 사진을 휴대폰 갤러리(사진/글자국 앨범)에 저장.
 *  안드로이드 10 이상: MediaStore로 저장 — 저장 권한이 필요 없음.
 *  안드로이드 9 이하: 권한 없이 갤러리에 넣을 수 없어 "OLD"로 거절 → 앱이 공유 창을 열어 줌(거기서 '갤러리에 저장' 선택). */
@CapacitorPlugin(name = "GjGallery")
public class GjGallery extends Plugin {
    @PluginMethod
    public void save(PluginCall call) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) { call.reject("이 안드로이드 버전은 공유 창에서 저장해 주세요", "OLD"); return; }
        String data = call.getString("data"), name = call.getString("name", "geuljaguk.png");
        if (data == null) { call.reject("사진 내용이 없어요"); return; }
        int comma = data.indexOf(',');
        if (data.startsWith("data:") && comma > 0) data = data.substring(comma + 1);
        ContentResolver cr = getContext().getContentResolver();
        Uri uri = null;
        try {
            byte[] bytes = Base64.decode(data, Base64.DEFAULT);
            ContentValues v = new ContentValues();
            v.put(MediaStore.Images.Media.DISPLAY_NAME, name);
            v.put(MediaStore.Images.Media.MIME_TYPE, "image/png");
            v.put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/글자국");
            v.put(MediaStore.Images.Media.IS_PENDING, 1);
            uri = cr.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
            if (uri == null) throw new Exception("insert");
            try (OutputStream out = cr.openOutputStream(uri)) { if (out == null) throw new Exception("open"); out.write(bytes); }
            ContentValues done = new ContentValues();
            done.put(MediaStore.Images.Media.IS_PENDING, 0);
            cr.update(uri, done, null, null);
            JSObject r = new JSObject(); r.put("uri", uri.toString()); call.resolve(r);
        } catch (Exception e) {
            if (uri != null) { try { cr.delete(uri, null, null); } catch (Exception ignored) {} }
            call.reject("사진을 저장하지 못했어요", e);
        }
    }
}
