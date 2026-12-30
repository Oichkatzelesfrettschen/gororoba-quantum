"""What the lines are that isolated_tracklets.py counts as unread in the Center's file of isolated tracklets.

unread_lines.py itf.txt.gz
"""

import collections
import gzip
import sys


def unread(line):
    try:
        int(line[15:19]), int(line[20:22]), float(line[23:32]), int(line[32:34]), int(line[45:47])
        if int(line[15:19]) < 1996 or line[14] in "sv":
            return False
        if not 0 <= int(line[32:34]) <= 7 or line[44] != "+" or not 20 <= int(line[45:47]) <= 45:
            return False
        int(line[35:37]), float(line[38:44]), int(line[48:50]), float(line[51:56])
    except ValueError, IndexError:
        return True
    return False


def main(path):
    kinds, example = collections.Counter(), {}
    with gzip.open(path, "rt", errors="replace") as lines:
        for line in lines:
            if unread(line):
                kinds[line[14:15]] += 1
                example.setdefault(line[14:15], line.rstrip())
    for kind, count in kinds.most_common():
        print(f"{count} unread lines with {kind!r} in column 15, such as: {example[kind]}")
    print("In the Center's format 's' marks a satellite observation's second line, the spacecraft's place.")


if __name__ == "__main__":
    main(sys.argv[1])
