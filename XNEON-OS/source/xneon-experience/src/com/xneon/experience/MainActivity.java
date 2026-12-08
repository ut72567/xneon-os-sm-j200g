package com.xneon.experience;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Typeface;
import android.os.Build;
import android.os.Bundle;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/**
 * First-class ABOUT XNEON OS product identity and system overview activity.
 */
public class MainActivity extends Activity {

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

        // Hero Identity Banner
        LinearLayout hero = XneonUi.makeCard(this);
        hero.setGravity(Gravity.CENTER_HORIZONTAL);
        hero.setBackground(XneonUi.cardBg(this, XneonUi.SURFACE_PRIMARY, XneonUi.ACCENT_CYAN, 16f));

        ImageView logo = new ImageView(this);
        logo.setImageResource(R.drawable.xneon_emblem);
        int logoSz = XneonUi.dp(this, 84);
        LinearLayout.LayoutParams llp = new LinearLayout.LayoutParams(logoSz, logoSz);
        llp.bottomMargin = XneonUi.dp(this, 12);
        logo.setLayoutParams(llp);

        TextView title = new TextView(this);
        title.setText("XNEON OS");
        title.setTextColor(XneonUi.TEXT_PRIMARY);
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 26f);
        title.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        title.setLetterSpacing(0.08f);

        TextView release = new TextView(this);
        release.setText(XneonUi.getProp("ro.xneon.release", "XNEON OS 1.0"));
        release.setTextColor(XneonUi.ACCENT_CYAN);
        release.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f);
        release.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));

        TextView motto = new TextView(this);
        motto.setText("WE INVENT.");
        motto.setTextColor(XneonUi.ACCENT_EMERALD);
        motto.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f);
        motto.setLetterSpacing(0.18f);
        motto.setPadding(0, XneonUi.dp(this, 6), 0, XneonUi.dp(this, 4));

        TextView org = new TextView(this);
        org.setText("XNEON Technologies");
        org.setTextColor(XneonUi.TEXT_SECONDARY);
        org.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12.5f);

        hero.addView(logo);
        hero.addView(title);
        hero.addView(release);
        hero.addView(motto);
        hero.addView(org);
        root.addView(hero);

        // Quick link to XNEON Features
        root.addView(XneonUi.makeActionRow(
                this,
                "XNEON Features",
                "Personalization, accents, status bar, animations & power",
                new View.OnClickListener() {
                    @Override public void onClick(View v) {
                        startActivity(new Intent(MainActivity.this, FeaturesActivity.class));
                    }
                }));

        // Verified Identity & Live Software Card
        root.addView(XneonUi.makeSectionTitle(this, "Operating System Identity"));
        LinearLayout idCard = XneonUi.makeCard(this);
        XneonUi.addInfoRow(this, idCard, "Product", XneonUi.getProp("ro.xneon.release", "XNEON OS 1.0"), true);
        XneonUi.addInfoRow(this, idCard, "Organization", "XNEON Technologies", true);
        XneonUi.addInfoRow(this, idCard, "Founder & CEO", "Shivansh Ranjan Tripathi", true);
        XneonUi.addInfoRow(this, idCard, "Lead Developer", "Shivansh Ranjan Tripathi", true);
        XneonUi.addInfoRow(this, idCard, "Product Philosophy", "WE INVENT.", true);
        XneonUi.addInfoRow(this, idCard, "Platform & Base",
                "Android " + Build.VERSION.RELEASE + " (API " + Build.VERSION.SDK_INT + ") / Base: LineageOS "
                        + XneonUi.getProp("ro.lineage.build.version", "17.1"), true);
        XneonUi.addInfoRow(this, idCard, "Device",
                "Samsung Galaxy J2 (" + Build.MODEL + " / " + Build.DEVICE + ")", false);
        root.addView(idCard);

        // Live Runtime Build Details
        root.addView(XneonUi.makeSectionTitle(this, "Software & Kernel Telemetry"));
        LinearLayout swCard = XneonUi.makeCard(this);
        XneonUi.addInfoRow(this, swCard, "XNEON OS Version", XneonUi.getProp("ro.xneon.version", "1.0"), true);
        XneonUi.addInfoRow(this, swCard, "Build Number", Build.DISPLAY, true);
        XneonUi.addInfoRow(this, swCard, "Android Security Patch Level", Build.VERSION.SECURITY_PATCH, true);
        XneonUi.addInfoRow(this, swCard, "Build Date", XneonUi.formatBuildDate(), true);
        XneonUi.addInfoRow(this, swCard, "Kernel Version", XneonUi.readFirstLine("/proc/version", "Unavailable"), false);
        root.addView(swCard);

        // Dedicated Subpages A–E
        root.addView(XneonUi.makeSectionTitle(this, "Details & Documentation"));
        root.addView(makeSubpageRow("About XNEON Technologies",
                "Organization profile, mission & architecture", SubpageActivity.PAGE_ORG));
        root.addView(makeSubpageRow("Development Team",
                "Leadership, engineering & upstream attribution", SubpageActivity.PAGE_TEAM));
        root.addView(makeSubpageRow("Open Source & Licenses",
                "AOSP, LineageOS & third-party legal notices", SubpageActivity.PAGE_LICENSES));
        root.addView(makeSubpageRow("Version Information",
                "Fingerprint, tags, ABI & patch details", SubpageActivity.PAGE_VERSION));
        root.addView(makeSubpageRow("System Information",
                "Live CPU, RAM, storage, display & battery stats", SubpageActivity.PAGE_SYSTEM));

        scroll.addView(root);
        setContentView(scroll);
    }

    private LinearLayout makeSubpageRow(String title, String sub, final String page) {
        return XneonUi.makeActionRow(this, title, sub, new View.OnClickListener() {
            @Override public void onClick(View v) {
                openSubpage(page);
            }
        });
    }

    private void openSubpage(String page) {
        Intent i = new Intent(this, SubpageActivity.class);
        i.putExtra(SubpageActivity.EXTRA_PAGE, page);
        startActivity(i);
    }
}
