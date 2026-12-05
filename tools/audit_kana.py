# STATUS: audit tool, not a build step - Shift-JIS kana scan
"""Find Shift-JIS kana runs left anywhere in a ROM, grouped by file.

Textures are handled by audit_untouched.py (rendered and looked at), so .tex
hits are only counted, never decoded.  Everything else is written to
build/audit/kana_<label>.txt as UTF-8, one line per run, because the console
cannot print Japanese.
"""
import os
import sys

import ndspy.rom

KANA = range(0x829F, 0x82F2)


def is_lead(b):
    return 0x81 <= b <= 0x9F or 0xE0 <= b <= 0xFC


def scan(path, label):
    rom = ndspy.rom.NintendoDSRom.fromFile(path)
    data = open(path, 'rb').read()
    ranges = []
    for i in range(len(rom.files)):
        entry, name = rom.files[i], rom.filenames.filenameOf(i)
        if not name or not entry:
            continue
        try:
            start, length = entry[0], entry[1]
        except Exception:
            continue
        ranges.append((start, start + length, name))
    ranges.sort()

    def owner(off):
        for s, e, n in ranges:
            if s <= off < e:
                return n
        return '?'

    runs = {}
    i, n = 0, len(data)
    while i < n - 1:
        if is_lead(data[i]) and 0x40 <= data[i + 1] <= 0xFC and data[i + 1] != 0x7F:
            j, raw = i, b''
            while (j < n - 1 and is_lead(data[j])
                   and 0x40 <= data[j + 1] <= 0xFC and data[j + 1] != 0x7F):
                raw += data[j:j + 2]
                j += 2
            if len(raw) >= 8:
                try:
                    text = raw.decode('shift_jis')
                except Exception:
                    text = None
                if text and sum(1 for c in text if ord(c) in KANA) >= 3:
                    runs.setdefault(owner(i), []).append((i, text))
            i = j
        else:
            i += 1

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                       'build', 'audit', 'kana_%s.txt' % label)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh:
        for f in sorted(runs):
            for off, text in runs[f]:
                fh.write('%s  %#010x  %s\n' % (f, off, text))

    total = sum(len(v) for v in runs.values())
    print('%s: %d kana runs in %d files' % (label, total, len(runs)))
    for f in sorted(runs, key=lambda k: -len(runs[k])):
        if f.endswith('.tex'):
            print('  %-40s %4d  (texture, see the sheets)' % (f, len(runs[f])))
        else:
            print('  %-40s %4d' % (f, len(runs[f])))
    return runs


if __name__ == '__main__':
    scan(sys.argv[1], sys.argv[2])
