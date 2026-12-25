"""字をそろえる部品。見出しや名前をさがしたり、くらべたりするときだけに使う。"""
import re, unicodedata

def norm(s):
    """見出しをさがすときだけに使う。データに入れる字には使わない。"""
    return re.sub(r'\s', '', unicodedata.normalize('NFKC', s))
