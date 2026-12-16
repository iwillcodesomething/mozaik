import pytest

from mozaik.bio import ortam


def test_record_has_path():
    k = ortam.kayit()
    assert k["numpy"] and isinstance(k["simd"], list)


def test_merge_refuses_mixed_paths():
    a = dict(numpy="2.5.3", simd=["X86_V3"], cpu="A", disabled="")
    b = dict(numpy="2.5.3", simd=["X86_V3", "X86_V4"], cpu="B", disabled="")
    assert "X86_V3" in ortam.birlestir([a, dict(a, cpu="C")])
    with pytest.raises(SystemExit):
        ortam.birlestir([a, b])
    assert "kaydı yok" in ortam.birlestir([None])
