package com.simplehome.tv;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.media.tv.TvContract;
import android.media.tv.TvInputInfo;
import android.media.tv.TvInputManager;
import android.os.Bundle;
import android.provider.Settings;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.HorizontalScrollView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextClock;
import android.widget.TextView;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** The whole home screen: a clock, a row of chosen apps, and a row for TV inputs and settings. */
public class HomeActivity extends Activity {
    private static final String PREFS = "home";
    private static final String KEY_APPS = "apps";

    private static final int TILE = Color.rgb(34, 47, 61);
    private static final int TILE_FOCUSED = Color.rgb(62, 82, 104);
    private static final int ACCENT = Color.rgb(255, 180, 84);
    private static final int MUTED = Color.rgb(174, 188, 202);

    private static final class App {
        final String label;
        final Drawable icon;

        App(String label, Drawable icon) {
            this.label = label;
            this.icon = icon;
        }
    }

    private LinearLayout appRow;
    private LinearLayout tvRow;
    /** Installed TV apps by package name, sorted by label. */
    private Map<String, App> installed = new LinkedHashMap<>();

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(0, dp(32), 0, dp(24));
        root.setClipChildren(false);

        root.addView(clock("h:mm", "HH:mm", 72, Color.WHITE));
        root.addView(clock("EEEE, d MMMM", "EEEE, d MMMM", 22, MUTED));

        View spacer = new View(this);
        root.addView(spacer, new LinearLayout.LayoutParams(1, 0, 1));

        appRow = addRow(root);
        tvRow = addRow(root);
        setContentView(root);
    }

    /** Rebuilt each time the screen appears, so installs, removals and inputs stay up to date. */
    @Override
    protected void onResume() {
        super.onResume();
        refresh();
    }

    @Override
    public void onBackPressed() {
        // As the TV's home screen there is nothing to go back to.
        if (!isDefaultHome()) super.onBackPressed();
    }

    private void refresh() {
        View focused = getWindow().getDecorView().findFocus();
        Object focusedTag = focused == null ? null : focused.getTag();

        installed = findApps();
        appRow.removeAllViews();
        for (final String pkg : favourites()) {
            App app = installed.get(pkg);
            if (app == null) continue; // Uninstalled since it was picked.
            addTile(appRow, "app:" + pkg, app.label, app.icon, new Runnable() {
                @Override public void run() {
                    open(getPackageManager().getLeanbackLaunchIntentForPackage(pkg));
                }
            });
        }
        if (appRow.getChildCount() == 0) {
            appRow.addView(text(getString(R.string.no_apps), 20, MUTED));
        }

        tvRow.removeAllViews();
        addTvInputs();
        addTile(tvRow, "settings", getString(R.string.settings), getDrawable(R.drawable.ic_settings), new Runnable() {
            @Override public void run() {
                open(new Intent(Settings.ACTION_SETTINGS));
            }
        });
        addTile(tvRow, "choose", getString(R.string.choose_apps), getDrawable(R.drawable.ic_apps), new Runnable() {
            @Override public void run() {
                chooseApps();
            }
        });

        View target = focusedTag == null ? null : getWindow().getDecorView().findViewWithTag(focusedTag);
        if (target == null) target = appRow.getChildAt(0).isFocusable() ? appRow.getChildAt(0) : tvRow.getChildAt(0);
        target.requestFocus();
    }

    private void addTvInputs() {
        TvInputManager manager = (TvInputManager) getSystemService(Context.TV_INPUT_SERVICE);
        if (manager == null) return;

        addTile(tvRow, "live", getString(R.string.live_tv), getDrawable(R.drawable.ic_tv), new Runnable() {
            @Override public void run() {
                open(new Intent(Intent.ACTION_VIEW, TvContract.Channels.CONTENT_URI));
            }
        });
        for (final TvInputInfo input : manager.getTvInputList()) {
            // HDMI-CEC devices are listed again under the port they are plugged into.
            if (input.getType() != TvInputInfo.TYPE_HDMI || input.getParentId() != null) continue;
            CharSequence label = input.loadLabel(this);
            addTile(tvRow, "input:" + input.getId(), label == null ? "HDMI" : label.toString(),
                    getDrawable(R.drawable.ic_input), new Runnable() {
                @Override public void run() {
                    open(new Intent(Intent.ACTION_VIEW,
                            TvContract.buildChannelUriForPassthroughInput(input.getId())));
                }
            });
        }
    }

    private Map<String, App> findApps() {
        PackageManager pm = getPackageManager();
        Intent query = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LEANBACK_LAUNCHER);
        List<ResolveInfo> found = pm.queryIntentActivities(query, 0);
        Collections.sort(found, new ResolveInfo.DisplayNameComparator(pm));

        Map<String, App> apps = new LinkedHashMap<>();
        for (ResolveInfo info : found) {
            String pkg = info.activityInfo.packageName;
            if (pkg.equals(getPackageName()) || apps.containsKey(pkg)) continue;
            apps.put(pkg, new App(info.loadLabel(pm).toString(), info.activityInfo.loadIcon(pm)));
        }
        return apps;
    }

    private List<String> favourites() {
        String saved = prefs().getString(KEY_APPS, null);
        return saved == null
                ? Favourites.defaults(new ArrayList<>(installed.keySet()))
                : Favourites.decode(saved);
    }

    private void chooseApps() {
        final List<String> packages = new ArrayList<>(installed.keySet());
        final List<String> current = favourites();
        final boolean[] ticked = new boolean[packages.size()];
        String[] labels = new String[packages.size()];
        for (int i = 0; i < labels.length; i++) {
            labels[i] = installed.get(packages.get(i)).label;
            ticked[i] = current.contains(packages.get(i));
        }
        new AlertDialog.Builder(this)
                .setTitle(R.string.choose_apps)
                .setMultiChoiceItems(labels, ticked, (dialog, which, checked) -> ticked[which] = checked)
                .setNegativeButton(R.string.cancel, null)
                .setPositiveButton(R.string.done, (dialog, which) -> {
                    List<String> chosen = new ArrayList<>();
                    for (int i = 0; i < ticked.length; i++) {
                        if (ticked[i]) chosen.add(packages.get(i));
                    }
                    prefs().edit().putString(KEY_APPS,
                            Favourites.encode(Favourites.update(current, chosen))).apply();
                    refresh();
                })
                .show();
    }

    private void open(Intent intent) {
        try {
            if (intent != null) {
                startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
                return;
            }
        } catch (RuntimeException e) {
            // No app handles it, or the manufacturer has restricted it. Tell the user below.
        }
        Toast.makeText(this, R.string.cannot_open, Toast.LENGTH_LONG).show();
    }

    private boolean isDefaultHome() {
        ResolveInfo home = getPackageManager().resolveActivity(
                new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME),
                PackageManager.MATCH_DEFAULT_ONLY);
        return home != null && home.activityInfo.packageName.equals(getPackageName());
    }

    private SharedPreferences prefs() {
        return getSharedPreferences(PREFS, MODE_PRIVATE);
    }

    // ---- Views ----

    private LinearLayout addRow(LinearLayout root) {
        LinearLayout row = new LinearLayout(this);
        row.setClipChildren(false);
        row.setClipToPadding(false);
        // Side padding keeps tiles clear of the edges some TVs cut off.
        row.setPadding(dp(48), dp(12), dp(48), dp(12));
        HorizontalScrollView scroll = new HorizontalScrollView(this);
        scroll.setHorizontalScrollBarEnabled(false);
        scroll.setFocusable(false);
        scroll.addView(row);
        root.addView(scroll);
        return row;
    }

    private void addTile(LinearLayout row, String tag, String label, Drawable icon, final Runnable action) {
        final LinearLayout tile = new LinearLayout(this);
        tile.setTag(tag);
        tile.setOrientation(LinearLayout.VERTICAL);
        tile.setGravity(Gravity.CENTER);
        tile.setFocusable(true);
        tile.setClickable(true);
        tile.setContentDescription(label);
        tile.setBackground(tileBackground(false));
        tile.setPadding(dp(8), dp(8), dp(8), dp(8));

        ImageView image = new ImageView(this);
        image.setImageDrawable(icon);
        tile.addView(image, new LinearLayout.LayoutParams(dp(52), dp(52)));

        TextView name = text(label, 17, Color.WHITE);
        name.setGravity(Gravity.CENTER);
        name.setSingleLine(true);
        name.setEllipsize(TextUtils.TruncateAt.END);
        name.setPadding(0, dp(8), 0, 0);
        tile.addView(name);

        tile.setOnFocusChangeListener((view, focused) -> {
            view.setBackground(tileBackground(focused));
            float scale = focused ? 1.08f : 1f;
            view.animate().scaleX(scale).scaleY(scale).setDuration(120).start();
        });
        tile.setOnClickListener(view -> action.run());

        LinearLayout.LayoutParams size = new LinearLayout.LayoutParams(dp(148), dp(112));
        size.setMargins(0, 0, dp(18), 0);
        row.addView(tile, size);
    }

    private GradientDrawable tileBackground(boolean focused) {
        GradientDrawable shape = new GradientDrawable();
        shape.setColor(focused ? TILE_FOCUSED : TILE);
        shape.setCornerRadius(dp(14));
        if (focused) shape.setStroke(dp(3), ACCENT);
        return shape;
    }

    private TextClock clock(String format12, String format24, int size, int colour) {
        TextClock clock = new TextClock(this);
        clock.setFormat12Hour(format12);
        clock.setFormat24Hour(format24);
        clock.setTextSize(size);
        clock.setTextColor(colour);
        clock.setTypeface(Typeface.create("sans-serif-light", Typeface.NORMAL));
        clock.setIncludeFontPadding(false);
        clock.setPadding(dp(48), 0, dp(48), dp(6));
        clock.setLayoutParams(new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        return clock;
    }

    private TextView text(String value, int size, int colour) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(colour);
        return view;
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
