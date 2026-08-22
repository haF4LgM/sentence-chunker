'''Split long text into overlapping chunks that respect sentence boundaries.'''

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

BOUNDARY = re.compile(r'[.!?](?=\s)')

ABBREVIATIONS = frozenset(
    {
        'mr', 'mrs', 'ms', 'dr', 'prof', 'sr', 'jr', 'st', 'vs', 'etc',
        'e.g', 'i.e', 'fig', 'no', 'inc', 'ltd', 'co', 'approx',
    }
)


@dataclass(frozen=True)
class Chunk:
    '''One slice of the input text.'''

    index: int
    text: str
    start: int
    end: int
    sentences: int

    def as_dict(self):
        return asdict(self)


def split_sentences(text):
    '''Return (start, end) offsets for every sentence in text.'''
    spans = []
    start = 0
    for match in BOUNDARY.finditer(text):
        end = match.end()
        fragment = text[start:end]
        if not fragment.strip():
            continue
        if _ends_with_abbreviation(fragment):
            continue
        spans.append((start, end))
        start = end
    tail = start
    while tail < len(text) and text[tail].isspace():
        tail += 1
    if tail < len(text):
        spans.append((tail, len(text)))
    return _trim_spans(text, spans)


def chunk_text(text, size=1200, overlap=150):
    '''Pack sentences into chunks of at most size characters.'''
    _validate(size, overlap)
    spans = split_sentences(text)
    if not spans:
        return []
    spans = _explode_long_spans(text, spans, size)
    chunks = []
    cursor = 0
    while cursor < len(spans):
        last = cursor
        length = 0
        while last < len(spans):
            piece = spans[last][1] - spans[last][0]
            addition = piece + (1 if length else 0)
            if length + addition > size and last > cursor:
                break
            length += addition
            last += 1
        start = spans[cursor][0]
        end = spans[last - 1][1]
        chunks.append(
            Chunk(
                index=len(chunks),
                text=text[start:end],
                start=start,
                end=end,
                sentences=last - cursor,
            )
        )
        if last >= len(spans):
            break
        cursor = _overlap_cursor(spans, cursor, last, overlap)
    return chunks


def _validate(size, overlap):
    if size <= 0:
        raise ValueError('size must be a positive integer')
    if overlap < 0:
        raise ValueError('overlap must not be negative')
    if overlap >= size:
        raise ValueError('overlap must be smaller than size')


def _ends_with_abbreviation(fragment):
    match = re.search(r'([A-Za-z][A-Za-z.]*)\.$', fragment.rstrip())
    if match is None:
        return False
    return match.group(1).lower() in ABBREVIATIONS


def _trim_spans(text, spans):
    trimmed = []
    for start, end in spans:
        while start < end and text[start].isspace():
            start += 1
        while end > start and text[end - 1].isspace():
            end -= 1
        if end > start:
            trimmed.append((start, end))
    return trimmed


def _explode_long_spans(text, spans, size):
    expanded = []
    for start, end in spans:
        while end - start > size:
            cut = text.rfind(' ', start + 1, start + size)
            if cut <= start:
                cut = start + size
            expanded.append((start, cut))
            start = cut
            while start < end and text[start].isspace():
                start += 1
        if end > start:
            expanded.append((start, end))
    return expanded


def _overlap_cursor(spans, first, last, overlap):
    covered = 0
    index = last
    while index > first + 1 and covered < overlap:
        index -= 1
        covered += spans[index][1] - spans[index][0] + 1
    return index


def read_text(path):
    '''Read from a file path, or from stdin when path is None or a dash.'''
    if path in (None, '-'):
        return sys.stdin.read()
    return Path(path).read_text(encoding='utf-8')


def render_plain(chunks):
    return '\n\n'.join(chunk.text for chunk in chunks)


def render_json(chunks):
    return json.dumps([chunk.as_dict() for chunk in chunks], indent=2, ensure_ascii=False)


def build_parser():
    parser = argparse.ArgumentParser(
        prog='chunker',
        description='Split text into overlapping chunks on sentence boundaries.',
    )
    parser.add_argument('path', nargs='?', help='file to read, or - for stdin')
    parser.add_argument('--size', type=int, default=1200, help='maximum characters per chunk')
    parser.add_argument('--overlap', type=int, default=150, help='characters shared between chunks')
    parser.add_argument('--json', action='store_true', dest='as_json', help='emit JSON records')
    parser.add_argument('--output', type=Path, help='write results to this file')
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        chunks = chunk_text(read_text(args.path), size=args.size, overlap=args.overlap)
    except ValueError as exc:
        print(f'chunker: {exc}', file=sys.stderr)
        return 2
    except OSError as exc:
        print(f'chunker: {exc}', file=sys.stderr)
        return 1
    payload = render_json(chunks) if args.as_json else render_plain(chunks)
    if args.output is not None:
        args.output.write_text(payload + '\n', encoding='utf-8')
    else:
        print(payload)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
