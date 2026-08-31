"""Tests for the vdf codec and service parsing.

shortcuts.vdf belongs to Steam and holds the user's own entries, so a codec
bug means eating someone's library. These lock down the round-trip, the merge
filter, and that every service produces a distinct, launchable entry.
"""

import importlib.util
import struct
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / 'src' / 'tvdeck-shortcuts'


def load():
  spec = importlib.util.spec_from_loader('tvdeck_shortcuts', loader=None)
  mod = importlib.util.module_from_spec(spec)
  mod.__dict__['__file__'] = str(SRC)   # the module resolves paths from it
  body = SRC.read_text().split("if __name__")[0]
  exec(compile(body, str(SRC), 'exec'), mod.__dict__)
  return mod


m = load()
failures = []


def check(label, cond):
  print('%s %s' % ('ok  ' if cond else 'FAIL', label))
  if not cond:
    failures.append(label)


entry = m.build_entry('/home/deck/tvdeck/src/tvdeck', 'YouTube TV', None)
foreign = dict(entry, AppName='Hand made', tags={})
doc = {'shortcuts': {'0': entry, '1': foreign}}
blob = m.vdf_dump(doc)

check('round-trips without loss', m.vdf_load(blob) == doc)
check('serialisation is byte-stable', m.vdf_dump(m.vdf_load(blob)) == blob)
check('has the header Steam expects', blob.startswith(b'\x00shortcuts\x00'))
check('has the terminators Steam expects', blob.endswith(b'\x08\x08'))
check('appid has the non-Steam high bit', bool(m.shortcut_appid('"/x/tvdeck"', 'Netflix') & 0x80000000))
check('appid stored signed', entry['appid'] < 0)
check('merge keeps foreign entries',
      len([v for v in m.vdf_load(blob)['shortcuts'].values()
           if m.TAG not in (v.get('tags') or {}).values()]) == 1)

# A name with a space must survive as one argument, or launch breaks.
check('multi-word service is quoted in launch options',
      entry['LaunchOptions'] == 'launch "YouTube TV"')
single = m.build_entry('/x/tvdeck', 'Hulu', None)
check('single-word service is not needlessly quoted',
      single['LaunchOptions'] == 'launch Hulu')

names = [n for n, _, _ in m.services()]
check('services file parses', len(names) >= 6)
check('the six target services are present',
      all(x in names for x in ['YouTube TV', 'Netflix', 'Max', 'Apple TV', 'Hulu', 'Prime Video']))
check('every service has a url', all(u.startswith('http') for _, u, _ in m.services()))
ids = [m.shortcut_appid('"/x/tvdeck"', n) for n in names]
check('each service gets a distinct appid', len(set(ids)) == len(ids))

print()
if failures:
  print('%d failed: %s' % (len(failures), failures))
  sys.exit(1)
print('all tests passed')
