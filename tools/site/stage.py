#!/usr/bin/env python3
"""Stage the repository's markdown for the Quarto build into site-src/ (a throw-away copy; the originals are never edited).

Only two mechanical changes are made in the copies, so that Quarto/pandoc render them the way GitHub does:
  1. a thematic break written as a line `---` that follows a blank line is written as `***` (pandoc would otherwise try to
     read the text between two such lines as a YAML metadata block). Setext headings (`---` right under a text line)
     and fenced code blocks are left alone.
  2. relative links that point to a file which is not part of the site (scripts, JSON, data) are turned into links to the
     file on GitHub (main branch), so they do not break.
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import os, re, shutil, posixpath

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site-src')
RENAME = {'README.md': 'project-readme.md'}   # Quarto skips files called README.md
GH = 'https://github.com/Phuderoso/voynich-case-files/blob/main/'
GHTREE = 'https://github.com/Phuderoso/voynich-case-files/tree/main/'
ROOT_MD = ['README.md', 'AUTHORSHIP.md', 'CORRECTIONS.md', 'VERDICTS.md']
DIRS = ['case-file', 'journal', 'docs']
LINK = re.compile(r'(\]\()([^)\s]+)((?:\s+"[^"]*")?\))')


def staged_set():
    s = set(ROOT_MD)
    for d in DIRS:
        for f in os.listdir(os.path.join(ROOT, d)):
            if f.endswith('.md'):
                s.add(f'{d}/{f}')
    return s


def fix_links(text, rel, staged):
    base = posixpath.dirname(rel)

    def sub(m):
        url = m.group(2)
        if re.match(r'^([a-z]+:|#|//)', url):
            return m.group(0)
        path, _, frag = url.partition('#')
        if not path:
            return m.group(0)
        target = posixpath.normpath(posixpath.join(base, path))
        if target in staged:
            if target in RENAME:
                newp = posixpath.relpath(RENAME[target], base or '.')
                return m.group(1) + newp + (('#' + frag) if frag else '') + m.group(3)
            return m.group(0)
        if target.startswith('..'):
            return m.group(0)
        isdir = os.path.isdir(os.path.join(ROOT, target))
        new = (GHTREE if isdir else GH) + target + (('#' + frag) if frag else '')
        return m.group(1) + new + m.group(3)

    out, fence = [], False
    for line in text.split('\n'):
        if line.lstrip().startswith(('```', '~~~')):
            fence = not fence
        out.append(line if fence else LINK.sub(sub, line))
    return '\n'.join(out)


def fix_hr(text):
    lines = text.split('\n')
    fence = False
    for i, l in enumerate(lines):
        if l.lstrip().startswith(('```', '~~~')):
            fence = not fence
        if not fence and re.fullmatch(r'-{3,}\s*', l) and i > 0 and lines[i - 1].strip() == '':
            lines[i] = '***'
    return '\n'.join(lines)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    staged = staged_set()
    n = 0
    for rel in sorted(staged):
        src = os.path.join(ROOT, rel)
        if not os.path.exists(src):
            continue  # e.g. a page that does not exist yet
        text = open(src, encoding='utf-8').read()
        text = fix_links(fix_hr(text), rel, staged)
        dst = os.path.join(OUT, RENAME.get(rel, rel))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(text)
        n += 1
    print(f'staged {n} markdown files into site-src/')


if __name__ == '__main__':
    main()
