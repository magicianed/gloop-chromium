"""Gloop's own icons everywhere in the browser UI.

Electron Gloop drew every button and menu item with its own round stroke icons
(icons.json, from Electron Gloop's src/pages/shared/icons.js plus a few more in
the same style). This turns them into Chromium vector icons:

  * every Chromium icon the browser shows in its toolbar, address bar, tabs and
    menus is rewritten as the matching Gloop icon (REPLACE below), and
  * every Gloop icon is also added as its own icon, vector_icons::kGloop<Name>Icon,
    for the menu items Chromium shows without one (gloop-menu-icons.patch).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ICON_DIRS = (
    'components/vector_icons',
    'chrome/app/vector_icons',
    'ui/views/vector_icons',
    'components/omnibox/browser/vector_icons',
)
STROKE_WIDTH = 2.1

# Gloop icon -> the Chromium icons (file names without .icon) it stands in for.
REPLACE = {
    'back': 'arrow_back arrow_back_old arrow_back_chrome_refresh_old back_arrow_chrome_refresh_old back_arrow_old back_arrow_touch_old',
    'forward': 'arrow_forward arrow_forward_old forward_arrow_chrome_refresh_old forward_arrow_old forward_arrow_touch_old',
    'reload': 'reload_chrome_refresh_old reload_touch_old',
    'stop': 'navigate_stop_chrome_refresh_old navigate_stop_touch_old',
    'home': 'home home_old navigate_home_chrome_refresh_old navigate_home_touch_old',
    'star': 'star star_old star_chrome_refresh_old',
    'star*': 'star_active_chrome_refresh_old star_filled',
    'bookmark': 'bookmark_chrome_refresh_old bookmark_old bookmarks_lists_menu_old bookmark_manager bookmarks_manager_old bookmarks_side_panel_old bookmarks_side_panel_refresh_old bookmark_all_tabs_chrome_refresh_old',
    'plus': 'new_tab_refresh_old new_tab_old new_tab_in_group_refresh_old',
    'window': 'new_window new_window_old',
    'private': 'incognito incognito_old incognito_refresh_menu_old incognito_cr2023_old new_incognito_window_old',
    'history': 'history history_old history_chrome_refresh_old journeys_chrome_refresh_old journeys_old',
    'download': 'download download_menu_old download_toolbar_button_chrome_refresh_old download_toolbar_button_old',
    'print': 'print print_menu_old printer_old',
    'zoomin': 'zoom_in zoom_in_old zoom_plus_chrome_refresh_old zoom_plus_menu_refresh_old',
    'zoomout': 'zoom_out zoom_minus_chrome_refresh_old zoom_minus_menu_refresh_old zoom_minus_old',
    'fullscreen': 'fullscreen fullscreen_old fullscreen_refresh_old',
    'search': 'search search_old search_chrome_refresh_old search_menu_old find_in_page find_in_page_chrome_refresh_old',
    'gear': 'settings settings_old settings_chrome_refresh_old settings_menu_old settings_outline_old',
    'exit': 'exit_menu_old exit_to_app',
    'puzzle': 'extension_chrome_refresh_old extension_old chrome_extension extension_app_old',
    'key': 'password_manager password_manager_old password',
    'person': 'account_circle account_circle_old account_circle_chrome_refresh_old account_box account_box_old account_manage_chrome_refresh_old',
    'devices': 'devices devices_old devices_chrome_refresh_old',
    'cast': 'cast cast_old cast_chrome_refresh_old',
    'qr': 'qr_code qr_code_chrome_refresh_old qrcode_generator_custom',
    'grid': 'tab_group_old',
    'help': 'help help_old help_custom help_menu_old help_outline_old',
    'tools': 'more_tools_menu_old',
    'trash': 'delete delete_old trash_can_old trash_can_refresh_old',
    'edit': 'edit edit_old edit_chrome_refresh_old',
    'link': 'link link_old link_chrome_refresh_old',
    'open': 'open_in_new open_in_new_old open_in_new_chrome_refresh_old launch_old launch_chrome_refresh_old',
    'save': 'file_save file_save_old file_save_chrome_refresh_old',
    'copy': 'content_copy content_copy_old',
    'cut': 'content_cut',
    'paste': 'content_paste content_paste_old',
    'pip': 'picture_in_picture picture_in_picture_old picture_in_picture_alt picture_in_picture_alt_old',
    'sound': 'volume_up volume_up_old volume_up_chrome_refresh_old',
    'mute': 'volume_off volume_off_chrome_refresh_old',
    'microphone': 'mic mic_old mic_chrome_refresh_old',
    'geolocation': 'location_on location_on_old location_on_chrome_refresh_old',
    'translate': 'translate translate_old g_translate',
    'pin': 'keep keep_old pin_old',
    'info': 'info info_old info_refresh_old info_outline_old info_chrome_refresh_old',
    'warn': 'warning warning_old warning_outline_old not_secure_warning_chrome_refresh_old not_secure_warning_old',
    # Secure pages show Gloop's lock in the address bar (Chromium draws a "tune" icon there).
    'lock': 'lock lock_old https_valid_old page_info_custom secure_page_info_chrome_refresh_old',
    'globe': 'http_chrome_refresh_old http_old public',
    'gauge': 'performance_old performance_speedometer_old speed',
    'source': 'code code_old code_chrome_refresh_old developer_tools_old',
    'reading': 'reading_list_old menu_book menu_book_chrome_refresh_old book',
    'split': 'split_scene split_scene_old',
    'sparkle': 'spark',
    'tab': 'tab tab_old',
    'sync': 'sync sync_old sync_chrome_refresh_old',
    'flask': 'science science_old',
    'feedback': 'feedback feedback_old',
    'smallclose': 'close close_old close_chrome_refresh_old close_small close_small_old tab_close tab_close_normal_old close_tab_chrome_refresh_old ic_close_old close_rounded_old',
    'page': 'page_chrome_refresh_old',
    'name': 'name_window_old',
    'send': 'send',
    'blob*': 'chrome_product product_old product_chrome_refresh_old',
}

HEADER = '// Gloop icon (gloop/icons.py), drawn like Electron Gloop\'s.\n\n'


def snake(name):
    return re.sub(r'[^a-z0-9]+', '_', re.sub(r'([a-z])([A-Z])', r'\1_\2', name).lower()).strip('_')


def num(v):
    v = round(v, 3)
    if v == int(v):
        return str(int(v))
    return ('%g' % v) + 'f'


TOKEN = re.compile(r'[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?')


def to_icon(d, fill=False):
    """SVG path data on a 24-unit grid -> Chromium .icon commands (all absolute)."""
    toks = TOKEN.findall(d)
    out = ['CANVAS_DIMENSIONS, 24,']
    if not fill:
        out.append('STROKE, %s,' % num(STROKE_WIDTH))
    else:
        out.append('FILL_RULE_NONZERO,')
    i = 0
    cmd = None
    x = y = sx = sy = 0.0
    last_c = last_q = None  # reflected control points for S/T

    def take(n):
        nonlocal i
        vals = [float(t) for t in toks[i:i + n]]
        if len(vals) != n:
            raise ValueError('bad path: %s' % d)
        i += n
        return vals

    while i < len(toks):
        t = toks[i]
        if re.match(r'[A-Za-z]', t):
            cmd = t
            i += 1
            if cmd in 'Zz':
                out.append('CLOSE,')
                x, y = sx, sy
                last_c = last_q = None
                continue
        elif cmd is None:
            raise ValueError('bad path: %s' % d)
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if c == 'M':
            nx, ny = take(2)
            x, y = ox + nx, oy + ny
            sx, sy = x, y
            out.append('MOVE_TO, %s, %s,' % (num(x), num(y)))
            cmd = 'l' if rel else 'L'  # extra pairs are line-tos
            last_c = last_q = None
        elif c == 'L':
            nx, ny = take(2)
            x, y = ox + nx, oy + ny
            out.append('LINE_TO, %s, %s,' % (num(x), num(y)))
            last_c = last_q = None
        elif c == 'H':
            (nx,) = take(1)
            x = (x if rel else 0.0) + nx
            out.append('LINE_TO, %s, %s,' % (num(x), num(y)))
            last_c = last_q = None
        elif c == 'V':
            (ny,) = take(1)
            y = (y if rel else 0.0) + ny
            out.append('LINE_TO, %s, %s,' % (num(x), num(y)))
            last_c = last_q = None
        elif c in 'CS':
            if c == 'C':
                x1, y1, x2, y2, nx, ny = take(6)
                x1, y1 = ox + x1, oy + y1
            else:
                x2, y2, nx, ny = take(4)
                x1, y1 = (2 * x - last_c[0], 2 * y - last_c[1]) if last_c else (x, y)
            x2, y2, nx, ny = ox + x2, oy + y2, ox + nx, oy + ny
            out.append('CUBIC_TO, %s,' % ', '.join(num(v) for v in (x1, y1, x2, y2, nx, ny)))
            last_c, last_q = (x2, y2), None
            x, y = nx, ny
        elif c in 'QT':
            if c == 'Q':
                x1, y1, nx, ny = take(4)
                x1, y1 = ox + x1, oy + y1
            else:
                nx, ny = take(2)
                x1, y1 = (2 * x - last_q[0], 2 * y - last_q[1]) if last_q else (x, y)
            nx, ny = ox + nx, oy + ny
            out.append('QUADRATIC_TO, %s,' % ', '.join(num(v) for v in (x1, y1, nx, ny)))
            last_q, last_c = (x1, y1), None
            x, y = nx, ny
        elif c == 'A':
            # Flags may be written without separators ("0 0 1" or "001").
            vals = []
            while len(vals) < 7:
                tok = toks[i]
                i += 1
                if len(vals) in (3, 4) and len(tok) > 1 and set(tok) <= set('01'):
                    for ch in tok:
                        vals.append(float(ch))
                else:
                    vals.append(float(tok))
            rx, ry, rot, large, sweep, nx, ny = vals[:7]
            nx, ny = ox + nx, oy + ny
            out.append('ARC_TO, %s, %s, %s, %d, %d, %s, %s,' % (
                num(rx), num(ry), num(rot), int(large), int(sweep), num(nx), num(ny)))
            x, y = nx, ny
            last_c = last_q = None
        else:
            raise ValueError('bad path command %s in %s' % (cmd, d))
    return HEADER + '\n'.join(out) + '\n'


def load():
    data = json.loads((HERE / 'icons.json').read_text(encoding='utf-8'))
    return data['stroke'], data['blob']


def where():
    return json.loads((HERE / 'icons.json').read_text(encoding='utf-8'))['where']


def files():
    """Chromium files this changes (for the workflows that unpack only those)."""
    out = {'components/vector_icons/BUILD.gn'}
    for paths in where().values():
        out.update(paths)
    return sorted(out)


def find(src, name):
    return [src / rel for rel in where().get(name, ()) if (src / rel).exists()]


def apply(src, write, read):
    stroke, blob = load()
    replaced = 0
    for key, names in REPLACE.items():
        if key == 'blob*':
            text = to_icon(blob, fill=True)
        elif key.endswith('*'):
            text = to_icon(stroke[key[:-1]], fill=True)
        else:
            text = to_icon(stroke[key])
        for name in names.split():
            paths = find(src, name)
            if not paths:
                raise SystemExit('gloop: no Chromium icon %s.icon' % name)
            for p in paths:
                write(p, text)
                replaced += 1

    # Every Gloop icon as vector_icons::kGloop<Name>Icon.
    build = src / 'components' / 'vector_icons' / 'BUILD.gn'
    gn = read(build)
    anchor = '      "account_circle.icon",\n'
    if anchor not in gn:
        raise SystemExit('gloop: components/vector_icons/BUILD.gn changed')
    added = []
    for key in sorted(stroke):
        fname = 'gloop_%s.icon' % snake(key)
        write(src / 'components' / 'vector_icons' / fname, to_icon(stroke[key]))
        added.append(fname)
    write(src / 'components' / 'vector_icons' / 'gloop_blob.icon', to_icon(blob, fill=True))
    added.append('gloop_blob.icon')
    if '"gloop_back.icon"' not in gn:
        gn = gn.replace(anchor, ''.join('      "%s",\n' % f for f in added) + anchor, 1)
        write(build, gn)
    print('gloop: %d Chromium icons drawn as Gloop icons, %d Gloop icons added' % (replaced, len(added)))
