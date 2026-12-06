package com.geuljaguk.app.widget;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffXfermode;
import android.graphics.RadialGradient;
import android.graphics.RectF;
import android.graphics.Shader;
import android.os.Bundle;
import android.widget.RemoteViews;
import com.geuljaguk.app.MainActivity;
import com.geuljaguk.app.R;
import java.util.Calendar;
import java.util.Random;

/** v11.198: '시간 따라 바뀌는 하늘' 위젯 (4×2)
 *  큰 시계(TextClock — 분마다 저절로 바뀜) + 시간대별 한 줄. 배경 하늘이 새벽·아침·낮·노을·저녁·밤으로 바뀜(30분마다·앱을 닫을 때 다시 그림). */
public class SkyWidget extends AppWidgetProvider {

    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, build(c, m, id));
    }

    @Override
    public void onAppWidgetOptionsChanged(Context c, AppWidgetManager m, int id, Bundle o) {
        m.updateAppWidget(id, build(c, m, id));
    }

    @Override
    public void onReceive(Context c, Intent i) {
        super.onReceive(c, i);
        String a = i.getAction();
        if (Intent.ACTION_TIME_CHANGED.equals(a) || Intent.ACTION_TIMEZONE_CHANGED.equals(a) || Intent.ACTION_DATE_CHANGED.equals(a)) {
            AppWidgetManager m = AppWidgetManager.getInstance(c);
            onUpdate(c, m, m.getAppWidgetIds(new ComponentName(c, getClass())));
        }
    }

    /** 0 새벽(4~6) · 1 아침(6~9) · 2 낮(9~16) · 3 노을(16~19) · 4 저녁(19~21) · 5 밤(21~4) */
    static int skyOf(int h) {
        if (h >= 4 && h < 6) return 0;
        if (h >= 6 && h < 9) return 1;
        if (h >= 9 && h < 16) return 2;
        if (h >= 16 && h < 19) return 3;
        if (h >= 19 && h < 21) return 4;
        return 5;
    }
    private static final int[][] SKY = {
        { 0xFF2E3A63, 0xFF7C6F9E, 0xFFE9A98E },   // 새벽
        { 0xFFF6C89A, 0xFFF3A98A, 0xFFB9A6C9 },   // 아침
        { 0xFF6FB1E3, 0xFFA9D4F2, 0xFFEAF5FB },   // 낮
        { 0xFFF0A36B, 0xFFD9767A, 0xFF6F5B8E },   // 노을
        { 0xFF3B3F6B, 0xFF6A5A7E, 0xFFB07A88 },   // 저녁
        { 0xFF141C36, 0xFF26305A, 0xFF4A4370 },   // 밤
    };
    static boolean darkText(int sky) { return sky == 2; }   // 낮 하늘만 밝아서 진한 글씨

    static Bitmap drawSky(int w, int h, float dp, int sky) {
        Bitmap bm = Bitmap.createBitmap(Math.max(w, 10), Math.max(h, 10), Bitmap.Config.ARGB_8888);
        Canvas cv = new Canvas(bm);
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        float r = 22 * dp;
        RectF all = new RectF(0, 0, w, h);
        Path clip = new Path(); clip.addRoundRect(all, r, r, Path.Direction.CW);
        cv.save(); cv.clipPath(clip);
        int[] c = SKY[sky];
        p.setShader(new LinearGradient(0, 0, w * 0.35f, h, c, new float[] { 0f, 0.6f, 1f }, Shader.TileMode.CLAMP));
        cv.drawRect(all, p); p.setShader(null);
        Random rnd = new Random(42);
        if (sky == 5 || sky == 4 || sky == 0) {          // 별
            int n = sky == 5 ? 34 : 14;
            for (int i = 0; i < n; i++) {
                float x = rnd.nextFloat() * w, y = rnd.nextFloat() * h * (sky == 5 ? 0.9f : 0.5f), s = (0.6f + rnd.nextFloat() * 1.1f) * dp;
                p.setColor((rnd.nextInt(120) + 120) << 24 | 0xFFFFFF);
                cv.drawCircle(x, y, s, p);
            }
        }
        if (sky == 5 || sky == 4) {                       // 초승달
            float cx = w - 34 * dp, cy = 30 * dp, rr = 15 * dp;
            int sc = cv.saveLayer(0, 0, w, h, null);
            p.setColor(0xFFF6E7B0); cv.drawCircle(cx, cy, rr, p);
            p.setXfermode(new PorterDuffXfermode(PorterDuff.Mode.CLEAR)); cv.drawCircle(cx + 7 * dp, cy - 4 * dp, rr, p); p.setXfermode(null);
            cv.restoreToCount(sc);
        } else if (sky == 1 || sky == 3 || sky == 0) {     // 해·노을빛 번짐
            float cx = w * 0.84f, cy = sky == 1 ? h * 0.25f : h * 0.32f;   // 해는 오른쪽 위 — 아래 글과 겹치지 않게
            p.setShader(new RadialGradient(cx, cy, h * 0.7f, new int[] { 0xCCFFF1C9, 0x00FFF1C9 }, null, Shader.TileMode.CLAMP));
            cv.drawRect(all, p); p.setShader(null);
            p.setColor(0xF2FFF4D6); cv.drawCircle(cx, cy, 13 * dp, p);
        } else if (sky == 2) {                            // 구름
            p.setColor(0xB3FFFFFF);
            float y = h * 0.28f, x = w * 0.72f;
            cv.drawCircle(x, y, 14 * dp, p); cv.drawCircle(x + 16 * dp, y - 6 * dp, 17 * dp, p); cv.drawCircle(x + 34 * dp, y, 13 * dp, p);
            cv.drawRect(x, y, x + 34 * dp, y + 12 * dp, p);
        }
        cv.restore();
        return bm;
    }

    RemoteViews build(Context c, AppWidgetManager m, int wid) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_sky);
        Calendar now = Calendar.getInstance();
        int sky = skyOf(now.get(Calendar.HOUR_OF_DAY));
        try {
            float dp = c.getResources().getDisplayMetrics().density;
            Bundle o = m.getAppWidgetOptions(wid);
            int wDp = o != null ? o.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_WIDTH, 0) : 0;
            int hDp = o != null ? o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 0) : 0;
            if (wDp <= 0) wDp = 300;
            if (hDp <= 0) hDp = 150;
            float sc = Math.min(1f, 700f / (wDp * dp));
            v.setImageViewBitmap(R.id.w_bg, drawSky((int) (wDp * dp * sc), (int) (hDp * dp * sc), dp * sc, sky));
        } catch (Exception ignored) {}
        int ink = darkText(sky) ? 0xFF1F2A3A : 0xFFFFFFFF, ink2 = darkText(sky) ? 0xCC1F2A3A : 0xCCFFFFFF;
        String[] r = WidgetData.get(c).lineFor(now);
        v.setTextViewText(R.id.w_text, r[1]);
        v.setTextViewText(R.id.w_sub, "글자국 · " + r[0] + "의 한 줄");
        v.setTextColor(R.id.w_clock, ink);
        v.setTextColor(R.id.w_text, ink);
        v.setTextColor(R.id.w_sub, ink2);
        Intent open = new Intent(c, MainActivity.class);
        open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        v.setOnClickPendingIntent(R.id.w_root, PendingIntent.getActivity(c, 7201, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        return v;
    }
}
