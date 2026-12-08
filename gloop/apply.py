#!/usr/bin/env python3
"""Gloop changes applied on top of the Chromium source tree after the patches."""
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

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
    text = path.read_text(encoding='utf-8')
    for key, value in BRANDING.items():
        text, n = re.subn(r'^%s=.*$' % key, '%s=%s' % (key, value), text, flags=re.M)
        if n != 1:
            raise SystemExit('gloop: BRANDING key %s not found' % key)
    path.write_text(text, encoding='utf-8')
    print('gloop: branding set')


def icons(src):
    win = src / 'chrome' / 'app' / 'theme' / 'chromium' / 'win'
    for name in ('chromium.ico',):
        dst = win / name
        if not dst.exists():
            raise SystemExit('gloop: missing %s' % dst)
        shutil.copyfile(HERE / 'gloop.ico', dst)
    print('gloop: icon set')


def main(src):
    src = Path(src)
    branding(src)
    icons(src)


if __name__ == '__main__':
    main(sys.argv[1])
