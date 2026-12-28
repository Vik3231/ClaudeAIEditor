package com.simplehome.tv;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;

/** Which apps appear on the home screen, and in what order. No Android code, so it is easy to test. */
final class Favourites {
    static final int DEFAULT_COUNT = 6;

    /** Shown first if installed, before the user has picked anything. */
    private static final List<String> POPULAR = Arrays.asList(
            "com.google.android.youtube.tv",
            "com.netflix.ninja",
            "com.amazon.amazonvideo.livingroom",
            "in.startv.hotstar",
            "com.disney.disneyplus",
            "com.spotify.tv.android");

    private Favourites() {}

    static List<String> defaults(List<String> installed) {
        LinkedHashSet<String> picked = new LinkedHashSet<>(POPULAR);
        picked.retainAll(installed);
        for (String app : installed) {
            if (picked.size() >= DEFAULT_COUNT) break;
            picked.add(app);
        }
        return new ArrayList<>(picked);
    }

    /** Keeps the existing order, drops unticked apps and adds newly ticked ones at the end. */
    static List<String> update(List<String> current, Collection<String> ticked) {
        LinkedHashSet<String> result = new LinkedHashSet<>(current);
        result.retainAll(ticked);
        result.addAll(ticked);
        return new ArrayList<>(result);
    }

    static String encode(List<String> apps) {
        StringBuilder out = new StringBuilder();
        for (String app : apps) {
            if (out.length() > 0) out.append(',');
            out.append(app);
        }
        return out.toString();
    }

    static List<String> decode(String saved) {
        return saved.isEmpty() ? new ArrayList<String>() : new ArrayList<>(Arrays.asList(saved.split(",")));
    }
}
