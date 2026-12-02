import os

os.environ.setdefault('QT_OPENGL', 'software')

# Append rather than overwrite, in case anything else sets Chromium flags
flags = os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS', '')
for flag in ('--disable-gpu', '--disable-gpu-compositing'):
    if flag not in flags:
        flags = f'{flags} {flag}'.strip()
os.environ['QTWEBENGINE_CHROMIUM_FLAGS'] = flags
open(os.path.join(os.environ.get('TEMP', '.'), 'openlp_rthook.txt'), 'w').write(
    f"{os.environ['QT_OPENGL']} | {os.environ['QTWEBENGINE_CHROMIUM_FLAGS']}")

import logging

logging.getLogger(__name__).warning('rthook: QT_OPENGL=%s flags=%s',
                                    os.environ['QT_OPENGL'],
                                    os.environ['QTWEBENGINE_CHROMIUM_FLAGS'])
