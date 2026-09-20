# sentence-chunker

Split long notes, transcripts, and eval logs into overlapping chunks that end
on sentence boundaries, so downstream retrieval keeps whole thoughts together.

## Quick start

```console
$ python chunker.py notes.txt --size 120 --overlap 20
The eval harness ran 42 prompts overnight. Every response was logged to sqlite.

Dr. Chen reviewed the failures on Monday. Most misses came from truncated context.
```

Read from stdin when no path is given:

```console
$ cat notes.txt | python chunker.py --size 200 --overlap 30 --json
[
  {
    "index": 0,
    "text": "The eval harness ran 42 prompts overnight.",
    "start": 0,
    "end": 43,
    "sentences": 1
  }
]
```

## How it works

The splitter scans for `.`, `!`, or `?` followed by whitespace. A short
abbreviation list (`dr`, `etc`, `e.g`, `fig`) stops "Dr. Chen" from turning into
two sentences. Sentences are packed greedily until the next one would push the
chunk past `--size`; then the tail of the chunk is repeated at the start of the
next chunk until `--overlap` characters are covered.

A single sentence longer than `--size` is cut at the last space that fits, so
chunks never exceed the limit.

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `path` | stdin | File to read, or `-` for stdin |
| `--size` | 1200 | Maximum characters per chunk |
| `--overlap` | 150 | Characters shared with the previous chunk |
| `--json` | off | Emit records with offsets instead of plain text |
| `--output` | stdout | Write the result to a file |

Exit codes: `0` success, `1` unreadable input, `2` invalid size or overlap.

## Output format

Plain mode prints chunks separated by a blank line. `--json` prints a list of
records with `index`, `text`, `start`, `end`, and `sentences`; `start` and `end`
are character offsets into the original file.

## Project layout

```
chunker.py             splitter, CLI, and renderers
tests/test_chunker.py  sentence and chunk edge cases
tests/test_cli.py      exit codes and output modes
```

## Development

```console
$ git clone https://github.com/haF4LgM/sentence-chunker
$ cd sentence-chunker
$ python -m unittest discover -s tests -v
```

Only the Python standard library is used; there is nothing to install.

## Limits

Offsets point into the input string, so normalising text first will shift them.
Abbreviation handling is a fixed list rather than a trained model. Licensed
under MIT; see LICENSE.
