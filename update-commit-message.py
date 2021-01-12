#!/usr/bin/env python
# Copyright 2021 The Chromium Authors. All rights reserved.
# Use of this source code is governed by a BSD-style license that can be
# found in the LICENSE file.
# based on an almost identical script by: jyrki@google.com (Jyrki Alakuijala)

"""Updates the commit message used in the auto-roller.

Merges several small commit logs into a single more useful commit message.

Usage:
  update_commit_message.py
"""

import os
import platform
import re
import subprocess
import sys
import tempfile


RE = r".+ Roll ([^ ]+) from (\w+) to (\w+)"
URL = "https://chromium.googlesource.com/external/github.com/KhronosGroup"


def git(*args):
    exe = 'git.bat' if platform.system() == 'Windows' else 'git'
    return subprocess.check_output([exe] + list(args)).strip()


def process_lines(desc):
    lines = []
    prog = re.compile(RE)

    rolls = dict()

    # Scan through the lines of the commit messsage looking for auto-roller messages.
    # Coaslece these into groups based on the repo. This won't be robust to various
    # message formats. An alternate approach would be to read DEPS files directly.
    for line in desc.split('\n'):
        match = prog.match(line)
        if match:
            dep, begin, end = match.group(1), match.group(2), match.group(3)
            if dep in rolls:
                rolls[dep][0] = begin
            else:
                rolls[dep] = [begin, end]
        else:
            if rolls:
                lines.append('Changed dependencies:')
                for dep, v in sorted(rolls.iteritems()):
                    begin, end = v
                    lines.append('* %s: %s/%s.git/+log/%s..%s' % (dep, URL, dep, begin, end))
                rolls = None
            lines.append(line)
    return '\n'.join(lines)


def main():
    desc = git('show', '-s', '--format=%B')
    processed = process_lines(desc)

    with tempfile.NamedTemporaryFile(delete=False) as ntf:
        ntf.write(processed)
        ntf.close()
        git('commit', '--amend', '--no-edit', '--file=%s' % ntf.name)
        os.unlink(ntf.name)


if __name__ == '__main__':
    sys.exit(main())
