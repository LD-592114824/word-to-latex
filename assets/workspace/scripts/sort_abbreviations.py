"""Sort one abbreviation list by label without rewriting the item contents."""

from __future__ import annotations

import argparse
from pathlib import Path
import re


ENVIRONMENT = re.compile(r'^([ \t]*\\begin\{abbreviate\}[^\n]*\n)(.*?)(^[ \t]*\\end\{abbreviate\})',
                         re.MULTILINE | re.DOTALL)
ITEM = re.compile(r'^[ \t]*\\item\[([^\]\n]+)\]', re.MULTILINE)


def sort_abbreviations(text: str) -> str:
    envs = list(ENVIRONMENT.finditer(text))
    if len(envs) != 1:
        raise ValueError('需要一个完整的 abbreviate 环境。')
    env = envs[0]
    body = env[2]
    items = list(ITEM.finditer(body))
    if not items:
        return text
    all_items = re.findall(r'^[ \t]*\\item\b', body, flags=re.MULTILINE)
    if len(all_items) != len(items):
        raise ValueError('请为每项写出单行的 \\item[缩写] 标签。')
    ends = [m.start() for m in items[1:]] + [len(body)]
    blocks = [(item[1].strip().casefold(), body[item.start():end]) for item, end in zip(items, ends)]
    sorted_body = body[:items[0].start()] + ''.join(block for _, block in sorted(blocks, key=lambda block: block[0]))
    return text[:env.start(2)] + sorted_body + text[env.end(2):]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        result = sort_abbreviations(args.source.read_text(encoding='utf-8-sig'))
        args.output.write_text(result, encoding='utf-8')
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
