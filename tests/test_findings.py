"""Fast checks on the finding registry. The full accuracy run happens in
the 'dogruluk' CI job (python -m mozaik.validation)."""
from mozaik.validation import load_all
from mozaik.validation.registry import GECTI


def test_registry_ids_unique_and_v1_complete():
    ids = [f.id for f in load_all()]
    assert len(ids) == len(set(ids))
    v1 = [i for i in ids if i.startswith("V1-")]
    assert len(v1) >= 20


def test_core_dopamine_findings_pass():
    by_id = {f.id: f for f in load_all()}
    for fid in ("V1-01", "V1-02", "V1-03", "V1-04"):
        assert by_id[fid].fn().status == GECTI, fid
