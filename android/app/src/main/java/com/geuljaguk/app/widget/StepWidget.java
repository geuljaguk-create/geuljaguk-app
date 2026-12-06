package com.geuljaguk.app.widget;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Bundle;
import android.widget.RemoteViews;
import com.geuljaguk.app.MainActivity;
import com.geuljaguk.app.R;
import java.util.Calendar;
import java.util.HashSet;
import java.util.Set;

/** v11.198: '한 걸음 도장 찍기' 위젯 (4×2)
 *  오늘의 명언의 '오늘의 한 걸음'을 보여 주고, '했어요'를 누르면 이번 주 그 요일에 도장이 찍힘.
 *  기록은 이 휴대폰에만(SharedPreferences gj_step / done = 날짜 번호 모음), 최근 60일만 남김. 한 번 더 누르면 오늘 도장을 지움(잘못 눌렀을 때). */
public class StepWidget extends AppWidgetProvider {
    static final String ACT_TOGGLE = "com.geuljaguk.app.STEP_TOGGLE";
    private static final String PREF = "gj_step", KEY = "done";
    private static final int[] STAMPS = { R.id.w_s0, R.id.w_s1, R.id.w_s2, R.id.w_s3, R.id.w_s4, R.id.w_s5, R.id.w_s6 };
    private static final String[] DAYS = { "월", "화", "수", "목", "금", "토", "일" };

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
        if (ACT_TOGGLE.equals(a)) toggleToday(c);
        if (ACT_TOGGLE.equals(a) || Intent.ACTION_TIME_CHANGED.equals(a) || Intent.ACTION_TIMEZONE_CHANGED.equals(a) || Intent.ACTION_DATE_CHANGED.equals(a)) {
            AppWidgetManager m = AppWidgetManager.getInstance(c);
            onUpdate(c, m, m.getAppWidgetIds(new ComponentName(c, getClass())));
        }
    }

    static Set<String> done(Context c) {
        return new HashSet<>(c.getSharedPreferences(PREF, Context.MODE_PRIVATE).getStringSet(KEY, new HashSet<>()));
    }

    private static void toggleToday(Context c) {
        long today = WidgetData.dayIndex(Calendar.getInstance());
        Set<String> s = done(c), keep = new HashSet<>();
        String t = String.valueOf(today);
        if (s.contains(t)) s.remove(t); else s.add(t);
        for (String x : s) { try { if (today - Long.parseLong(x) < 60) keep.add(x); } catch (Exception ignored) {} }
        SharedPreferences.Editor e = c.getSharedPreferences(PREF, Context.MODE_PRIVATE).edit();
        e.putStringSet(KEY, keep).apply();
    }

    RemoteViews build(Context c, AppWidgetManager m, int wid) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_step);
        WidgetLook look = WidgetLook.read(c);
        try {
            float dp = c.getResources().getDisplayMetrics().density;
            Bundle o = m.getAppWidgetOptions(wid);
            int wDp = o != null ? o.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_WIDTH, 0) : 0;
            int hDp = o != null ? o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 0) : 0;
            if (wDp <= 0) wDp = 300;
            if (hDp <= 0) hDp = 150;
            float sc = Math.min(1f, 700f / (wDp * dp));
            v.setImageViewBitmap(R.id.w_bg, look.draw((int) (wDp * dp * sc), (int) (hDp * dp * sc), dp * sc));
        } catch (Exception ignored) {}
        v.setTextColor(R.id.w_text, look.ink);
        v.setTextColor(R.id.w_label, look.ink2);
        v.setTextColor(R.id.w_sub, look.ink2);

        Calendar now = Calendar.getInstance();
        WidgetData.Quote q = WidgetData.get(c).quoteFor(now);
        v.setTextViewText(R.id.w_text, !q.step.isEmpty() ? q.step : (q.guide.isEmpty() ? q.text : q.guide));   // 한 걸음에서 실천을 권하는 한 문장(전체는 눌러서 앱에서)

        long today = WidgetData.dayIndex(now);
        int dow = now.get(Calendar.DAY_OF_WEEK);           // 일=1 … 토=7
        int fromMon = (dow + 5) % 7;                       // 월=0 … 일=6
        long mon = today - fromMon;
        Set<String> s = done(c);
        int n = 0;
        for (int k = 0; k < 7; k++) {
            long d = mon + k;
            boolean on = s.contains(String.valueOf(d));
            if (on) n++;
            v.setTextViewText(STAMPS[k], DAYS[k]);
            v.setInt(STAMPS[k], "setBackgroundResource", on ? R.drawable.w_stamp_on : (d == today ? R.drawable.w_stamp_today : R.drawable.w_stamp_off));
            v.setTextColor(STAMPS[k], on ? 0xFFFFFFFF : (d == today ? 0xFFA0442C : look.ink2));
        }
        boolean todayDone = s.contains(String.valueOf(today));
        v.setTextViewText(R.id.w_sub, n == 0 ? "이번 주 첫 도장을 찍어 보세요" : "이번 주 " + n + "번 했어요");
        v.setTextViewText(R.id.w_btn, todayDone ? "오늘 했어요 ✓" : "✓ 했어요");
        v.setInt(R.id.w_btn, "setBackgroundResource", todayDone ? R.drawable.w_btn_done : R.drawable.w_btn);
        v.setTextColor(R.id.w_btn, todayDone ? 0xFF6B4A32 : 0xFFFFFFFF);

        // '했어요' → 도장 찍기/지우기
        Intent t = new Intent(c, StepWidget.class).setAction(ACT_TOGGLE);
        v.setOnClickPendingIntent(R.id.w_btn, PendingIntent.getBroadcast(c, 7101, t, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        // 나머지 → 오늘의 명언으로 앱 열기
        Intent open = new Intent(c, MainActivity.class);
        open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        if (q.id > 0) { open.setAction(Intent.ACTION_VIEW); open.setData(Uri.parse("https://geuljaguk-e0920.web.app/q/" + q.id + "/")); }
        v.setOnClickPendingIntent(R.id.w_root, PendingIntent.getActivity(c, 7102, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        return v;
    }
}
