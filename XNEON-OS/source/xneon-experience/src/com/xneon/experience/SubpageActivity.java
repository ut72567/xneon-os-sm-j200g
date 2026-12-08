package com.xneon.experience;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.Typeface;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.StatFs;
import android.text.format.Formatter;
import android.util.DisplayMetrics;
import android.util.TypedValue;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.BufferedReader;
import java.io.FileReader;

/**
 * Dedicated subpages A–E for About XNEON OS.
 */
public class SubpageActivity extends Activity {
    public static final String EXTRA_PAGE = "xneon_page";
    public static final String PAGE_ORG = "org";
    public static final String PAGE_TEAM = "team";
    public static final String PAGE_LICENSES = "licenses";
    public static final String PAGE_VERSION = "version";
    public static final String PAGE_SYSTEM = "system";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        String page = getIntent().getStringExtra(EXTRA_PAGE);
        if (page == null) page = PAGE_ORG;

        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(XneonUi.BG_OLED);
        scroll.setFillViewport(true);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        int pad = XneonUi.dp(this, 16);
        root.setPadding(pad, XneonUi.dp(this, 24), pad, XneonUi.dp(this, 28));

        TextView header = new TextView(this);
        header.setTextColor(XneonUi.TEXT_PRIMARY);
        header.setTextSize(TypedValue.COMPLEX_UNIT_SP, 22f);
        header.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        header.setPadding(0, 0, 0, XneonUi.dp(this, 14));
        root.addView(header);

        if (PAGE_ORG.equals(page)) {
            header.setText("About XNEON Technologies");
            LinearLayout card = XneonUi.makeCard(this);
            TextView body = new TextView(this);
            body.setText(
                    "XNEON Technologies is the independent software engineering organization behind "
                    + "XNEON OS. Built under the guiding philosophy \"WE INVENT.\", XNEON OS delivers "
                    + "a cohesive dark-first operating experience engineered specifically for efficiency, "
                    + "clarity, and hardware longevity on constrained mobile platforms.\n\n"
                    + "XNEON OS 1.0 for Samsung Galaxy J2 (SM-J200G) preserves verified hardware HALs "
                    + "and kernel stability while transforming system UI, launcher ergonomics, settings, "
                    + "visual identity, and privacy defaults.");
            body.setTextColor(XneonUi.TEXT_SECONDARY);
            body.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f);
            body.setLineSpacing(0f, 1.32f);
            card.addView(body);
            root.addView(card);

            LinearLayout meta = XneonUi.makeCard(this);
            XneonUi.addInfoRow(this, meta, "Organization", "XNEON Technologies", true);
            XneonUi.addInfoRow(this, meta, "Flagship Product", "XNEON OS", true);
            XneonUi.addInfoRow(this, meta, "Product Philosophy", "WE INVENT.", false);
            root.addView(meta);

        } else if (PAGE_TEAM.equals(page)) {
            header.setText("Development Team");
            LinearLayout card = XneonUi.makeCard(this);
            XneonUi.addInfoRow(this, card, "Founder & CEO", "Shivansh Ranjan Tripathi", true);
            XneonUi.addInfoRow(this, card, "Lead Developer", "Shivansh Ranjan Tripathi", true);
            XneonUi.addInfoRow(this, card, "Organization", "XNEON Technologies", true);
            XneonUi.addInfoRow(this, card, "Target Architecture", "Exynos 3475 / ARMv7-A (SM-J200G)", true);
            XneonUi.addInfoRow(this, card, "Upstream Foundation", "Android 10 (AOSP) & LineageOS 17.1 Contributors", false);
            root.addView(card);

        } else if (PAGE_LICENSES.equals(page)) {
            header.setText("Open Source & Licenses");
            LinearLayout card = XneonUi.makeCard(this);
            TextView body = new TextView(this);
            body.setText(
                    "XNEON OS 1.0 is built upon the Android Open Source Project (AOSP) and LineageOS 17.1.\n\n"
                    + "All upstream open-source copyright notices, Apache 2.0, GPLv2/LGPL, BSD, MIT, and "
                    + "third-party acknowledgements are preserved intact in /system/etc/NOTICE.html.gz "
                    + "and THIRD_PARTY_NOTICES.md.\n\n"
                    + "Tap below to open the complete system-wide open-source license notice document.");
            body.setTextColor(XneonUi.TEXT_SECONDARY);
            body.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f);
            body.setLineSpacing(0f, 1.30f);
            card.addView(body);
            root.addView(card);

            root.addView(XneonUi.makeActionRow(
                    this,
                    "View System Open-Source Licenses",
                    "Opens /system/etc/NOTICE.html.gz via Android License Viewer",
                    new View.OnClickListener() {
                        @Override public void onClick(View v) {
                            try {
                                startActivity(new Intent("android.settings.LICENSE"));
                            } catch (Throwable t) {
                                Toast.makeText(SubpageActivity.this, "License viewer unavailable", Toast.LENGTH_SHORT).show();
                            }
                        }
                    }));

        } else if (PAGE_VERSION.equals(page)) {
            header.setText("Version Information");
            LinearLayout card = XneonUi.makeCard(this);
            XneonUi.addInfoRow(this, card, "XNEON OS Release", XneonUi.getProp("ro.xneon.release", "XNEON OS 1.0"), true);
            XneonUi.addInfoRow(this, card, "XNEON Version", XneonUi.getProp("ro.xneon.version", "1.0"), true);
            XneonUi.addInfoRow(this, card, "Android Version", Build.VERSION.RELEASE + " (SDK " + Build.VERSION.SDK_INT + ")", true);
            XneonUi.addInfoRow(this, card, "Base Platform", "LineageOS " + XneonUi.getProp("ro.lineage.build.version", "17.1"), true);
            XneonUi.addInfoRow(this, card, "Security Patch Level", Build.VERSION.SECURITY_PATCH, true);
            XneonUi.addInfoRow(this, card, "Vendor Security Patch",
                    XneonUi.getProp("ro.lineage.build.vendor_security_patch", "Unknown"), true);
            XneonUi.addInfoRow(this, card, "Build ID / Display", Build.ID + " / " + Build.DISPLAY, true);
            XneonUi.addInfoRow(this, card, "Build Fingerprint", Build.FINGERPRINT, true);
            XneonUi.addInfoRow(this, card, "Build Tags / Type", Build.TAGS + " / " + Build.TYPE, true);
            XneonUi.addInfoRow(this, card, "Supported ABIs", String.join(", ", Build.SUPPORTED_ABIS), false);
            root.addView(card);

        } else {
            header.setText("System Information");
            LinearLayout hw = XneonUi.makeCard(this);
            DisplayMetrics dm = getResources().getDisplayMetrics();
            ActivityManager am = (ActivityManager) getSystemService(ACTIVITY_SERVICE);
            ActivityManager.MemoryInfo mi = new ActivityManager.MemoryInfo();
            if (am != null) am.getMemoryInfo(mi);

            StatFs dataFs = new StatFs(Environment.getDataDirectory().getPath());
            StatFs sysFs = new StatFs(Environment.getRootDirectory().getPath());

            Intent bat = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
            String batStr = "Unavailable";
            if (bat != null) {
                int lvl = bat.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
                int scale = bat.getIntExtra(BatteryManager.EXTRA_SCALE, 100);
                int mv = bat.getIntExtra(BatteryManager.EXTRA_VOLTAGE, 0);
                int temp = bat.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, 0);
                int pct = scale > 0 ? (lvl * 100 / scale) : lvl;
                batStr = pct + "% (" + mv + " mV, " + (temp / 10.0f) + " C)";
            }

            XneonUi.addInfoRow(this, hw, "Model / Hardware", Build.MODEL + " / " + Build.HARDWARE, true);
            XneonUi.addInfoRow(this, hw, "Board / Platform",
                    Build.BOARD + " / " + XneonUi.getProp("ro.board.platform", "exynos"), true);
            XneonUi.addInfoRow(this, hw, "CPU Architecture", readCpuSummary(), true);
            XneonUi.addInfoRow(this, hw, "Total RAM / Available",
                    Formatter.formatFileSize(this, mi.totalMem) + " / "
                            + Formatter.formatFileSize(this, mi.availMem)
                            + (mi.lowMemory ? " (Low Memory)" : ""), true);
            XneonUi.addInfoRow(this, hw, "Data Storage (Free / Total)",
                    Formatter.formatFileSize(this, dataFs.getAvailableBytes()) + " / "
                            + Formatter.formatFileSize(this, dataFs.getTotalBytes()), true);
            XneonUi.addInfoRow(this, hw, "System Partition (Free / Total)",
                    Formatter.formatFileSize(this, sysFs.getAvailableBytes()) + " / "
                            + Formatter.formatFileSize(this, sysFs.getTotalBytes()), true);
            XneonUi.addInfoRow(this, hw, "Display",
                    dm.widthPixels + " x " + dm.heightPixels + " px (" + dm.densityDpi + " dpi)", true);
            XneonUi.addInfoRow(this, hw, "Battery", batStr, true);
            XneonUi.addInfoRow(this, hw, "Kernel", XneonUi.readFirstLine("/proc/version", "Unavailable"), false);
            root.addView(hw);
        }

        scroll.addView(root);
        setContentView(scroll);
    }

    private String readCpuSummary() {
        int cores = Runtime.getRuntime().availableProcessors();
        String hw = "";
        try (BufferedReader br = new BufferedReader(new FileReader("/proc/cpuinfo"))) {
            String line;
            while ((line = br.readLine()) != null) {
                if (line.startsWith("Hardware") || line.startsWith("model name")) {
                    int idx = line.indexOf(':');
                    if (idx > 0) hw = line.substring(idx + 1).trim();
                }
            }
        } catch (Throwable ignored) {}
        return cores + " cores" + (hw.isEmpty() ? "" : " (" + hw + ")");
    }
}
