package com.xneon.experience;

import android.app.Activity;
import android.app.UiModeManager;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Bundle;
import android.os.PowerManager;
import android.provider.Settings;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.widget.CompoundButton;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;

/**
 * XNEON Features control center backed exclusively by real Android 10 APIs,
 * OverlayManager RRO packages, Settings.Global/System, and LineageParts screens.
 */
public class FeaturesActivity extends Activity {

    private static final String[][] ACCENTS = {
            {"XNEON Cyan", "com.xneon.overlay.accent.cyan", "#00E5FF"},
            {"XNEON Emerald", "com.xneon.overlay.accent.emerald", "#00F5A0"},
            {"XNEON Violet", "com.xneon.overlay.accent.violet", "#9D6BFF"},
            {"XNEON Solar", "com.xneon.overlay.accent.solar", "#FFB300"},
            {"XNEON Crimson", "com.xneon.overlay.accent.crimson", "#FF4D6D"},
    };

    private static final String[][] FONTS = {
            {"Roboto (Default)", ""},
            {"Lato", "org.lineageos.overlay.font.lato"},
            {"Rubik", "org.lineageos.overlay.font.rubik"},
            {"Noto Serif", "com.android.theme.font.notoserifsource"},
    };

    private static final String[][] ICON_SHAPES = {
            {"XNEON Prism", "com.xneon.overlay.iconshape.prism"},
            {"Squircle", "com.android.theme.icon.squircle"},
            {"Rounded Rect", "com.android.theme.icon.roundedrect"},
            {"Teardrop", "com.android.theme.icon.teardrop"},
    };

    private static final String[][] ANIM_SCALES = {
            {"Off (0.0x — Fastest)", "0.0"},
            {"Snappy (0.5x)", "0.5"},
            {"Balanced (0.75x)", "0.75"},
            {"Standard (1.0x)", "1.0"},
    };

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(XneonUi.BG_OLED);
        scroll.setFillViewport(true);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        int pad = XneonUi.dp(this, 16);
        root.setPadding(pad, XneonUi.dp(this, 24), pad, XneonUi.dp(this, 28));

        TextView header = new TextView(this);
        header.setText("XNEON Features");
        header.setTextColor(XneonUi.TEXT_PRIMARY);
        header.setTextSize(TypedValue.COMPLEX_UNIT_SP, 24f);
        header.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));

        TextView sub = new TextView(this);
        sub.setText("Hardware-verified customization & performance controls");
        sub.setTextColor(XneonUi.TEXT_SECONDARY);
        sub.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13f);
        sub.setPadding(0, XneonUi.dp(this, 4), 0, XneonUi.dp(this, 16));
        root.addView(header);
        root.addView(sub);

        // 1. Dark Mode & OLED Theme
        root.addView(XneonUi.makeSectionTitle(this, "Theme & Display Surface"));
        LinearLayout darkCard = XneonUi.makeCard(this);
        final UiModeManager umm = (UiModeManager) getSystemService(UI_MODE_SERVICE);
        LinearLayout darkRow = new LinearLayout(this);
        darkRow.setOrientation(LinearLayout.HORIZONTAL);
        darkRow.setGravity(Gravity.CENTER_VERTICAL);
        TextView darkLbl = new TextView(this);
        darkLbl.setText("System Dark / OLED Mode");
        darkLbl.setTextColor(XneonUi.TEXT_PRIMARY);
        darkLbl.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15f);
        darkLbl.setLayoutParams(new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        Switch darkSwitch = new Switch(this);
        if (umm != null) {
            darkSwitch.setChecked(umm.getNightMode() == UiModeManager.MODE_NIGHT_YES);
            darkSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
                @Override public void onCheckedChanged(CompoundButton b, boolean checked) {
                    umm.setNightMode(checked ? UiModeManager.MODE_NIGHT_YES : UiModeManager.MODE_NIGHT_NO);
                    toast(checked ? "XNEON OLED Dark enabled" : "Light mode enabled");
                }
            });
        }
        darkRow.addView(darkLbl);
        darkRow.addView(darkSwitch);
        darkCard.addView(darkRow);
        root.addView(darkCard);

        // 2. XNEON Accent Color Configuration
        root.addView(XneonUi.makeSectionTitle(this, "XNEON Accent Color"));
        LinearLayout accentCard = XneonUi.makeCard(this);
        for (int i = 0; i < ACCENTS.length; i++) {
            final String name = ACCENTS[i][0];
            final String pkg = ACCENTS[i][1];
            final int col = Color.parseColor(ACCENTS[i][2]);
            boolean active = XneonUi.isOverlayEnabled(this, pkg);
            accentCard.addView(makeChoiceRow(name, active ? "Active" : "Tap to apply", col, new View.OnClickListener() {
                @Override public void onClick(View v) {
                    if (XneonUi.setOverlayExclusive(FeaturesActivity.this, pkg)) {
                        toast("Accent set to " + name);
                        recreate();
                    } else {
                        toast("Failed to apply accent overlay");
                    }
                }
            }));
        }
        root.addView(accentCard);

        // 3. System Font Configuration
        root.addView(XneonUi.makeSectionTitle(this, "Typography & Fonts"));
        LinearLayout fontCard = XneonUi.makeCard(this);
        for (String[] f : FONTS) {
            final String label = f[0];
            final String pkg = f[1];
            boolean active = !pkg.isEmpty() && XneonUi.isOverlayEnabled(this, pkg);
            fontCard.addView(makeChoiceRow(label, active ? "Active" : "Tap to apply", XneonUi.ACCENT_CYAN, new View.OnClickListener() {
                @Override public void onClick(View v) {
                    if (pkg.isEmpty()) {
                        for (String[] other : FONTS) {
                            if (!other[1].isEmpty()) XneonUi.setOverlayEnabled(FeaturesActivity.this, other[1], false);
                        }
                        toast("Font reset to Roboto Default");
                        recreate();
                    } else if (XneonUi.setOverlayExclusive(FeaturesActivity.this, pkg)) {
                        toast("Font set to " + label);
                        recreate();
                    }
                }
            }));
        }
        root.addView(fontCard);

        // 4. Icon Shape Configuration
        root.addView(XneonUi.makeSectionTitle(this, "Icon Shape"));
        LinearLayout shapeCard = XneonUi.makeCard(this);
        for (String[] s : ICON_SHAPES) {
            final String label = s[0];
            final String pkg = s[1];
            boolean active = XneonUi.isOverlayEnabled(this, pkg);
            shapeCard.addView(makeChoiceRow(label, active ? "Active" : "Tap to apply", XneonUi.ACCENT_EMERALD, new View.OnClickListener() {
                @Override public void onClick(View v) {
                    if (XneonUi.setOverlayExclusive(FeaturesActivity.this, pkg)) {
                        toast("Icon shape set to " + label);
                        recreate();
                    }
                }
            }));
        }
        root.addView(shapeCard);

        // 5. Animation & Performance Scale
        root.addView(XneonUi.makeSectionTitle(this, "Animation Speed (1 GB RAM Tuning)"));
        LinearLayout animCard = XneonUi.makeCard(this);
        float curScale = Settings.Global.getFloat(getContentResolver(), Settings.Global.ANIMATOR_DURATION_SCALE, 1.0f);
        for (String[] a : ANIM_SCALES) {
            final String label = a[0];
            final float val = Float.parseFloat(a[1]);
            boolean active = Math.abs(curScale - val) < 0.05f;
            animCard.addView(makeChoiceRow(label, active ? "Active" : "Applies to window, transition & animator",
                    XneonUi.ACCENT_CYAN, new View.OnClickListener() {
                        @Override public void onClick(View v) {
                            Settings.Global.putFloat(getContentResolver(), Settings.Global.WINDOW_ANIMATION_SCALE, val);
                            Settings.Global.putFloat(getContentResolver(), Settings.Global.TRANSITION_ANIMATION_SCALE, val);
                            Settings.Global.putFloat(getContentResolver(), Settings.Global.ANIMATOR_DURATION_SCALE, val);
                            toast("Animation scale set to " + val + "x");
                            recreate();
                        }
                    }));
        }
        root.addView(animCard);

        // 6. Real System Control Shortcuts (Status Bar, QS, Navigation, Lock Screen, Battery)
        root.addView(XneonUi.makeSectionTitle(this, "System & Interface Controls"));
        root.addView(makeLaunchActionRow("Status Bar & Quick Settings",
                "Clock position, battery percentage, brightness & pulldown",
                "org.lineageos.lineageparts.STATUS_BAR_SETTINGS"));
        root.addView(makeLaunchActionRow("Buttons & Hardware Keys",
                "Power menu, volume wake & hardware button actions",
                "org.lineageos.lineageparts.BUTTON_SETTINGS"));
        root.addView(XneonUi.makeActionRow(this, "Navigation Bar & Gestures",
                "3-button, 2-button or gesture navigation",
                new View.OnClickListener() {
                    @Override public void onClick(View v) {
                        launchComponent("com.android.settings",
                                "com.android.settings.Settings$GestureNavigationSettingsActivity",
                                Settings.ACTION_DISPLAY_SETTINGS);
                    }
                }));
        root.addView(makeLaunchActionRow("Lock Screen & Security",
                "Screen lock, notifications & trust preferences",
                Settings.ACTION_SECURITY_SETTINGS));
        PowerManager pm = (PowerManager) getSystemService(POWER_SERVICE);
        String saverSub = (pm != null && pm.isPowerSaveMode()) ? "Battery Saver is currently ON" : "Manage Battery Saver & power preferences";
        root.addView(makeLaunchActionRow("Battery Saver & Power", saverSub, Settings.ACTION_BATTERY_SAVER_SETTINGS));

        scroll.addView(root);
        setContentView(scroll);
    }

    private LinearLayout makeLaunchActionRow(String title, String sub, final String action) {
        return XneonUi.makeActionRow(this, title, sub, new View.OnClickListener() {
            @Override public void onClick(View v) {
                launchAction(action);
            }
        });
    }

    private View makeChoiceRow(String title, String sub, int dotColor, View.OnClickListener onClick) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(XneonUi.dp(this, 4), XneonUi.dp(this, 8), XneonUi.dp(this, 4), XneonUi.dp(this, 8));
        row.setClickable(true);
        row.setFocusable(true);
        row.setOnClickListener(onClick);

        View dot = new View(this);
        dot.setBackground(XneonUi.cardBg(this, dotColor, dotColor, 8f));
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(XneonUi.dp(this, 14), XneonUi.dp(this, 14));
        dlp.rightMargin = XneonUi.dp(this, 12);
        dot.setLayoutParams(dlp);

        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setLayoutParams(new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));

        TextView t = new TextView(this);
        t.setText(title);
        t.setTextColor(XneonUi.TEXT_PRIMARY);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14.5f);

        TextView s = new TextView(this);
        s.setText(sub);
        s.setTextColor("Active".equals(sub) ? XneonUi.ACCENT_CYAN : XneonUi.TEXT_MUTED);
        s.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);

        col.addView(t);
        col.addView(s);
        row.addView(dot);
        row.addView(col);
        return row;
    }

    private void launchAction(String action) {
        try {
            startActivity(new Intent(action));
        } catch (Throwable t) {
            toast("Setting screen unavailable");
        }
    }

    private void launchComponent(String pkg, String cls, String fallbackAction) {
        try {
            Intent i = new Intent();
            i.setClassName(pkg, cls);
            startActivity(i);
        } catch (Throwable t) {
            launchAction(fallbackAction);
        }
    }

    private void toast(String msg) {
        Toast.makeText(this, msg, Toast.LENGTH_SHORT).show();
    }
}
