import json
import re

from mozaik.demo.__main__ import build


def test_page_is_self_contained(tmp_path):
    path = build(tmp_path, only=["kortizol", "ufuk"])
    html = path.read_text(encoding="utf-8")
    assert "http://" not in html.replace("http://www.w3.org/2000/svg", "")
    assert "<script src" not in html
    data = json.loads(re.search(r"const DATA = (.*?);\nconst META", html, re.S).group(1))
    assert [d["key"] for d in data] == ["kortizol", "ufuk"]
    for d in data:
        for v in d["chart"]["variants"].values():
            assert len(v["y"]) == len(d["chart"]["x"])
