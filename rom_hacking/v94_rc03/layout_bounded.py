"""Experimental row-buffer guard for V94 RC03. Not a permanent renderer patch.
Adapted from V92-P04's word-preserving greedy layout; additionally measures
encoded bytes. row_bytes and rows must be supplied from a verified scene.
"""
def layout(text, width, rows, advance, encode, row_bytes):
    if width <= 0 or rows <= 0 or row_bytes <= 1 or not text or '\0' in text or '\n' in text:
        raise ValueError('Invalid layout input')
    if any(c in text for c in '＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×'):
        raise ValueError('Control-bearing text requires explicit layout')
    words = text.split(' ')
    if not all(words):
        raise ValueError('Whitespace requires review')
    def fits(s):
        b = encode(s)
        a = [advance(c) for c in s]
        if b'\0' in b or not all(x > 0 for x in a):
            raise ValueError('Invalid encoding or metric')
        return sum(a) <= width and len(b) + 1 <= row_bytes
    lines, line = [], ''
    for word in words:
        if not fits(word):
            raise ValueError('Indivisible word exceeds native capacity')
        candidate = line + ' ' + word if line else word
        if fits(candidate):
            line = candidate
        else:
            lines.append(line)
            line = word
    lines.append(line)
    if ' '.join(lines) != text or not all(fits(s) for s in lines):
        raise ValueError('Text, width or byte capacity mismatch')
    return [lines[i:i+rows] for i in range(0, len(lines), rows)]
