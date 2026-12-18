#!/usr/bin/env python3
"""Gloop changes applied on top of the Chromium source tree after the patches."""
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import icons as gloop_icons  # noqa: E402


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)

BRANDING = {
    'COMPANY_FULLNAME': 'Gloop',
    'COMPANY_SHORTNAME': 'Gloop',
    'PRODUCT_FULLNAME': 'Gloop',
    'PRODUCT_SHORTNAME': 'Gloop',
    'PRODUCT_INSTALLER_FULLNAME': 'Gloop Installer',
    'PRODUCT_INSTALLER_SHORTNAME': 'Gloop Installer',
    'COPYRIGHT': 'Copyright @LASTCHANGE_YEAR@ Gloop and The Chromium Authors. All rights reserved.',
}


def branding(src):
    path = src / 'chrome' / 'app' / 'theme' / 'chromium' / 'BRANDING'
    text = read(path)
    for key, value in BRANDING.items():
        text, n = re.subn(r'^%s=.*$' % key, '%s=%s' % (key, value), text, flags=re.M)
        if n != 1:
            raise SystemExit('gloop: BRANDING key %s not found' % key)
    write(path, text)
    print('gloop: branding set')


def icons(src):
    win = src / 'chrome' / 'app' / 'theme' / 'chromium' / 'win'
    for name in ('chromium.ico',):
        dst = win / name
        if not dst.exists():
            raise SystemExit('gloop: missing %s' % dst)
        shutil.copyfile(HERE / 'gloop.ico', dst)
    # The logo Chromium shows in its own pages and dialogs.
    for rel, size in LOGO_FILES:
        dst = src / rel
        if not dst.exists():
            raise SystemExit('gloop: missing %s' % dst)
        shutil.copyfile(HERE / 'logo' / ('logo_%d.png' % size), dst)
    print('gloop: icon set')


LOGO_FILES = tuple(
    [('chrome/app/theme/chromium/product_logo_%d.png' % s, s) for s in (16, 24, 48, 64, 128, 256)] +
    [('chrome/app/theme/default_100_percent/chromium/product_logo_%d.png' % s, s) for s in (16, 32)] +
    [('chrome/app/theme/default_200_percent/chromium/product_logo_%d.png' % s, 2 * s) for s in (16, 32)])


# Places where Chromium's UI says its own name. "The Chromium Authors" (credits) and
# ChromiumOS stay. Translations of changed strings fall back to English
# (fallback_to_english="true"), so every language reads "Gloop".
NAME_FILES = (
    'chrome/app/chromium_strings.grd',
    'chrome/app/settings_chromium_strings.grdp',
    'components/components_chromium_strings.grd',
)
NAME_WORD = re.compile(r'\bChromium\b(?! Authors| OS\b)')
MESSAGE = re.compile(r'(<message\b[^>]*>)(.*?)(</message>)', re.S)


def names(src):
    total = 0
    for rel in NAME_FILES:
        path = src / rel
        text = read(path)
        count = [0]

        def body(m):
            new, n = NAME_WORD.subn('Gloop', m.group(2))
            count[0] += n
            return m.group(1) + new + m.group(3)

        text = MESSAGE.sub(body, text)
        if count[0] == 0:
            raise SystemExit('gloop: no product name found in %s' % rel)
        write(path, text)
        total += count[0]
    print('gloop: product name set in %d strings' % total)


# Defaults that keep Gloop close to zero work in the background (see PLAN.md).
FEATURES_ON = (
    # Background tabs beyond the 5 most recent freeze (thawed 5 s a minute so they stay
    # current), and stay frozen when memory is critically low.
    ('components/performance_manager/features.cc', 'kInfiniteTabsFreezing'),
    ('components/performance_manager/features.cc', 'kDisablePeriodicUnfreezeOnCriticalMemoryPressure'),
    # Discard a tab before Windows runs out of commit space (8 GB machines).
    ('components/performance_manager/features.cc', 'kDiscardOnCommitLimit'),
    # Small cross-site frames nobody touched (mostly ads) get low priority, fewer frames
    # and fewer timer wake-ups.
    ('components/performance_manager/features.cc', 'kUnimportantFramesPriority'),
    ('components/performance_manager/features.cc', 'kThrottleUnimportantFrameRate'),
    ('third_party/blink/common/features.cc', 'kThrottleUnimportantFrameTimers'),
    # Housekeeping work waits while a page loads or you type/scroll, so those stay smooth
    # (it still gets 30 s of every 5 min, so nothing starves).
    ('components/performance_manager/features.cc', 'kEnableBestEffortTaskInhibitingPolicy'),
    # The page you're loading gets the CPU first; tabs you close go away quickly.
    ('components/performance_manager/features.cc', 'kPMLoadingPageVoterV2'),
    ('components/performance_manager/features.cc', 'kBoostClosingTabs'),
    # JavaScript in hidden tabs runs at the lowest priority.
    ('content/public/common/content_features.cc', 'kIsolatesPriorityBestEffortWhenHidden'),
)

# Exact source edits: (file, old, new). Each old text must appear exactly once.
EDITS = (
    # Frozen tabs give their memory back (on by default only on Android upstream).
    ('third_party/blink/common/features.cc',
     re.compile(r'BASE_FEATURE\(kMemoryPurgeOnFreeze,\s*#if BUILDFLAG\(IS_ANDROID\)\s*'
                r'base::FEATURE_ENABLED_BY_DEFAULT\s*#else\s*base::FEATURE_DISABLED_BY_DEFAULT\s*#endif\s*\);'),
     'BASE_FEATURE(kMemoryPurgeOnFreeze, base::FEATURE_ENABLED_BY_DEFAULT);'),
    # Memory Saver on from the start.
    ('components/performance_manager/user_tuning/prefs.cc',
     re.compile(r'kMemorySaverModeState, static_cast<int>\(MemorySaverModeState::kDisabled\)\);'),
     'kMemorySaverModeState, static_cast<int>(MemorySaverModeState::kEnabled));'),
    # Memory Saver at its strongest ("Maximum" in Settings › Performance): tabs you haven't
    # looked at in a while give all their memory back sooner (they reload when you return).
    ('components/performance_manager/user_tuning/prefs.cc',
     re.compile(r'kMemorySaverModeAggressiveness,\s*static_cast<int>\(MemorySaverModeAggressiveness::kMedium\)\);'),
     'kMemorySaverModeAggressiveness,\n      static_cast<int>(MemorySaverModeAggressiveness::kAggressive));'),
    # Google's page process isn't kept running after you leave it (Chromium keeps it alive so the
    # next search starts a few milliseconds sooner).
    ('components/performance_manager/features.cc',
     re.compile(r'BASE_FEATURE\(kKeepDefaultSearchEngineRendererAlive,\s*#if BUILDFLAG\(IS_ANDROID\)\s*'
                r'base::FEATURE_DISABLED_BY_DEFAULT\s*#else\s*base::FEATURE_ENABLED_BY_DEFAULT\s*#endif\s*\);'),
     'BASE_FEATURE(kKeepDefaultSearchEngineRendererAlive, base::FEATURE_DISABLED_BY_DEFAULT);'),
    # Frames scrolled out of view (mostly ads) get background priority.
    ('components/performance_manager/features.cc',
     re.compile(r'"rendered_out_of_view_is_not_visible", false\}'),
     '"rendered_out_of_view_is_not_visible", true}'),
    # Nothing keeps running after the last window closes.
    ('chrome/browser/background/extensions/background_mode_manager.cc',
     re.compile(r'RegisterBooleanPref\(prefs::kBackgroundModeEnabled, true\);'),
     'RegisterBooleanPref(prefs::kBackgroundModeEnabled, false);'),
    # Picture-in-picture by itself when you leave a tab with a video playing (Settings can turn
    # it off): Chromium's browser-started auto PiP, which finds the page's main visible video,
    # allowed everywhere instead of asking each site.
    ('third_party/blink/renderer/platform/runtime_enabled_features.json5',
     re.compile(r'(name: "BrowserInitiatedAutomaticPictureInPicture",\s*public: true,\s*status: )"experimental"'),
     None),
    ('third_party/blink/renderer/platform/runtime_enabled_features.json5',
     re.compile(r'(name: "AutoPictureInPictureVideoHeuristics",\s*status: )"experimental"'),
     None),
    ('components/content_settings/core/browser/content_settings_registry.cc',
     re.compile(r'("auto-picture-in-picture", )CONTENT_SETTING_ASK'),
     None),
    # chrome.history.addUrl takes an optional title and time, so Gloop can bring your history over
    # from Electron Gloop with its dates (a time can only be in the past).
    ('chrome/common/extensions/api/history.json',
     re.compile(r'("id": "UrlDetails",\s*"type": "object",\s*"properties": \{\s*"url": \{[^{}]*\})'),
     lambda m: m.group(1) + ',\n'
     '          "title": {"type": "string", "optional": true, "description": "addUrl: the page title."},\n'
     '          "visitTime": {"type": "number", "optional": true, "description": "addUrl: when it was visited, in milliseconds since the epoch; not later than now."}'),
    ('chrome/browser/extensions/api/history/history_api.cc',
     re.compile(r'  hs->AddPage\(url, base::Time::Now\(\), history::SOURCE_EXTENSION\);\n'),
     '  base::Time time = base::Time::Now();\n'
     '  if (params->details.visit_time && *params->details.visit_time > 0) {\n'
     '    base::Time given = GetTime(*params->details.visit_time);\n'
     '    if (given < time) {\n'
     '      time = given;\n'
     '    }\n'
     '  }\n'
     '  hs->AddPage(url, time, history::SOURCE_EXTENSION);\n'
     '  if (params->details.title && !params->details.title->empty()) {\n'
     '    hs->SetPageTitle(url, base::UTF8ToUTF16(*params->details.title));\n'
     '  }\n'),
    # Gloop is light unless you pick dark (Customize Gloop > Appearance), like Electron Gloop.
    ('chrome/browser/themes/theme_service.cc',
     re.compile(r'prefs::kBrowserColorScheme,\s*std::to_underlying\(ThemeService::BrowserColorScheme::kSystem\)\);'),
     'prefs::kBrowserColorScheme,\n      std::to_underlying(ThemeService::BrowserColorScheme::kLight));'),
    # No tab search arrow in the tab strip, like Electron Gloop. Ctrl+Shift+A still opens it,
    # and its right-click menu can pin it back.
    ('chrome/browser/ui/tabs/tab_strip_prefs.cc',
     re.compile(r'registry->RegisterBooleanPref\(prefs::kTabSearchPinnedToTabstrip, true\);'),
     'registry->RegisterBooleanPref(prefs::kTabSearchPinnedToTabstrip, false);'),
    # No Google segmentation platform (on-device ML that ranks Chrome promos and modules). Gloop
    # shows none of them, and its sample compaction loops hundreds of times a second for minutes.
    ('components/segmentation_platform/public/features.cc',
     re.compile(r'BASE_FEATURE\(kSegmentationPlatformFeature,\s*"SegmentationPlatform",\s*base::FEATURE_ENABLED_BY_DEFAULT\);'),
     'BASE_FEATURE(kSegmentationPlatformFeature,\n             "SegmentationPlatform",\n             base::FEATURE_DISABLED_BY_DEFAULT);'),
    # No Chrome footer bar ("Gloop" link + Customize button) under Gloop's home page.
    ('components/search/ntp_features.cc',
     re.compile(r'BASE_FEATURE\(kNtpFooter, base::FEATURE_ENABLED_BY_DEFAULT\);'),
     'BASE_FEATURE(kNtpFooter, base::FEATURE_DISABLED_BY_DEFAULT);'),
)
# Edits whose replacement is None keep the captured start and change only the value after it.
STABLE = {'"experimental"': '"stable"', 'CONTENT_SETTING_ASK': 'CONTENT_SETTING_ALLOW'}


def defaults(src):
    for rel, name in FEATURES_ON:
        path = src / rel
        text = read(path)
        pat = re.compile(r'(BASE_FEATURE\(\s*%s\s*,\s*(?:"[^"]*"\s*,\s*)?)base::FEATURE_DISABLED_BY_DEFAULT(\s*\))' % name)
        text, n = pat.subn(r'\1base::FEATURE_ENABLED_BY_DEFAULT\2', text)
        if n != 1:
            raise SystemExit('gloop: feature %s not found off in %s' % (name, rel))
        write(path, text)
    for rel, pat, new in EDITS:
        path = src / rel
        text = read(path)
        if new is None:
            text, n = pat.subn(lambda m: m.group(1) + STABLE[m.group(0)[len(m.group(1)):]], text)
        elif callable(new):
            text, n = pat.subn(new, text)
        else:
            text, n = pat.subn(lambda m: new, text)
        if n != 1:
            raise SystemExit('gloop: edit not found in %s: %s' % (rel, pat.pattern[:60]))
        write(path, text)
    print('gloop: %d features on, %d defaults changed' % (len(FEATURES_ON), len(EDITS)))


def main(src):
    src = Path(src)
    branding(src)
    icons(src)
    gloop_icons.apply(src, write, read)
    names(src)
    defaults(src)


if __name__ == '__main__':
    main(sys.argv[1])
