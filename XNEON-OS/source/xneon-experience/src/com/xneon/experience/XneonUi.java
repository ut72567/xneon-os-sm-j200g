package com.xneon.experience;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Process;
import android.os.UserHandle;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.io.BufferedReader;
import java.io.FileReader;
import java.lang.reflect.Method;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * Shared XNEON OS design system UI primitives and runtime system inspection helpers.
 */
public final class XneonUi {
    public static final int BG_OLED = 0xFF000000;
    public static final int SURFACE_PRIMARY = 0xFF0B0E14;
    public static final int SURFACE_SECONDARY = 0xFF121722;
    public static final int SURFACE_ELEVATED = 0xFF1A2130;
    public static final int BORDER_SUBTLE = 0xFF222C3F;
    public static final int ACCENT_CYAN = 0xFF00E5FF;
    public static final int ACCENT_EMERALD = 0xFF00F5A0;
    public static final int TEXT_PRIMARY = 0xFFF4F7FB;
    public static final int TEXT_SECONDARY = 0xFF9AA8BE;
    public static final int TEXT_MUTED = 0xFF64748B;

    private XneonUi() {}

    public static int dp(Context ctx, float dp) {
        return Math.round(TypedValue.applyDimension(
                TypedValue.COMPLEX_UNIT_DIP, dp, ctx.getResources().getDisplayMetrics()));
    }

    public static GradientDrawable cardBg(Context ctx, int fillColor, int strokeColor, float radiusDp) {
        GradientDrawable gd = new GradientDrawable();
        gd.setColor(fillColor);
        gd.setCornerRadius(dp(ctx, radiusDp));
        gd.setStroke(dp(ctx, 1), strokeColor);
        return gd;
    }

    public static LinearLayout makeCard(Context ctx) {
        LinearLayout card = new LinearLayout(ctx);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackground(cardBg(ctx, SURFACE_PRIMARY, BORDER_SUBTLE, 14f));
        int p = dp(ctx, 16);
        card.setPadding(p, p, p, p);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.bottomMargin = dp(ctx, 12);
        card.setLayoutParams(lp);
        return card;
    }

    public static TextView makeSectionTitle(Context ctx, String text) {
        TextView tv = new TextView(ctx);
        tv.setText(text.toUpperCase(Locale.US));
        tv.setTextColor(ACCENT_CYAN);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11.5f);
        tv.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        tv.setLetterSpacing(0.10f);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(ctx, 6);
        lp.bottomMargin = dp(ctx, 8);
        tv.setLayoutParams(lp);
        return tv;
    }

    public static void addInfoRow(Context ctx, LinearLayout parent, String label, String value, boolean divider) {
        LinearLayout row = new LinearLayout(ctx);
        row.setOrientation(LinearLayout.VERTICAL);
        row.setPadding(0, dp(ctx, 6), 0, dp(ctx, 6));

        TextView lbl = new TextView(ctx);
        lbl.setText(label);
        lbl.setTextColor(TEXT_SECONDARY);
        lbl.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);

        TextView val = new TextView(ctx);
        val.setText(value == null || value.isEmpty() ? "Unavailable" : value);
        val.setTextColor(TEXT_PRIMARY);
        val.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14.5f);
        val.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));

        row.addView(lbl);
        row.addView(val);
        parent.addView(row);

        if (divider) {
            View div = new View(ctx);
            div.setBackgroundColor(0xFF1D2636);
            LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, dp(ctx, 1));
            dlp.topMargin = dp(ctx, 2);
            dlp.bottomMargin = dp(ctx, 2);
            div.setLayoutParams(dlp);
            parent.addView(div);
        }
    }

    public static LinearLayout makeActionRow(Context ctx, String title, String subtitle, View.OnClickListener onClick) {
        LinearLayout row = new LinearLayout(ctx);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setBackground(cardBg(ctx, SURFACE_SECONDARY, BORDER_SUBTLE, 12f));
        int p = dp(ctx, 14);
        row.setPadding(p, p, p, p);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.bottomMargin = dp(ctx, 10);
        row.setLayoutParams(lp);
        row.setClickable(true);
        row.setFocusable(true);
        row.setOnClickListener(onClick);

        LinearLayout texts = new LinearLayout(ctx);
        texts.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        texts.setLayoutParams(tlp);

        TextView t = new TextView(ctx);
        t.setText(title);
        t.setTextColor(TEXT_PRIMARY);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15f);
        t.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));

        TextView s = new TextView(ctx);
        s.setText(subtitle);
        s.setTextColor(TEXT_SECONDARY);
        s.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);
        s.setPadding(0, dp(ctx, 2), 0, 0);

        texts.addView(t);
        texts.addView(s);

        TextView arrow = new TextView(ctx);
        arrow.setText(">");
        arrow.setTextColor(ACCENT_CYAN);
        arrow.setTextSize(TypedValue.COMPLEX_UNIT_SP, 16f);
        arrow.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        arrow.setPadding(dp(ctx, 10), 0, 0, 0);

        row.addView(texts);
        row.addView(arrow);
        return row;
    }

    public static String getProp(String key, String fallback) {
        try {
            Class<?> sp = Class.forName("android.os.SystemProperties");
            Method get = sp.getMethod("get", String.class, String.class);
            String val = (String) get.invoke(null, key, fallback);
            return (val == null || val.trim().isEmpty()) ? fallback : val.trim();
        } catch (Throwable t) {
            return fallback;
        }
    }

    public static String readFirstLine(String path, String fallback) {
        try (BufferedReader br = new BufferedReader(new FileReader(path))) {
            String line = br.readLine();
            return line != null ? line.trim() : fallback;
        } catch (Throwable t) {
            return fallback;
        }
    }

    public static String formatBuildDate() {
        long ms = Build.TIME;
        if (ms <= 0) {
            return getProp("ro.build.date", "Unknown");
        }
        return new SimpleDateFormat("yyyy-MM-dd HH:mm z", Locale.US).format(new Date(ms));
    }

    public static boolean setOverlayExclusive(Context ctx, String packageName) {
        try {
            Class<?> omClass = Class.forName("android.content.om.OverlayManager");
            Object om = ctx.getSystemService(omClass);
            if (om == null) return false;
            UserHandle user = Process.myUserHandle();
            Method m = omClass.getMethod("setEnabledExclusiveInCategory", String.class, UserHandle.class);
            m.invoke(om, packageName, user);
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    public static boolean setOverlayEnabled(Context ctx, String packageName, boolean enabled) {
        try {
            Class<?> omClass = Class.forName("android.content.om.OverlayManager");
            Object om = ctx.getSystemService(omClass);
            if (om == null) return false;
            UserHandle user = Process.myUserHandle();
            Method m = omClass.getMethod("setEnabled", String.class, boolean.class, UserHandle.class);
            m.invoke(om, packageName, enabled, user);
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    public static boolean isOverlayEnabled(Context ctx, String packageName) {
        try {
            Class<?> omClass = Class.forName("android.content.om.OverlayManager");
            Object om = ctx.getSystemService(omClass);
            if (om == null) return false;
            UserHandle user = Process.myUserHandle();
            Method getInfo = omClass.getMethod("getOverlayInfo", String.class, UserHandle.class);
            Object info = getInfo.invoke(om, packageName, user);
            if (info == null) return false;
            Method isEnabled = info.getClass().getMethod("isEnabled");
            return Boolean.TRUE.equals(isEnabled.invoke(info));
        } catch (Throwable t) {
            return false;
        }
    }
}
