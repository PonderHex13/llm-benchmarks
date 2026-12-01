from pricing.config import load


def test_load(tmp_path):
    p = tmp_path / 'c.yaml'
    p.write_text('a: 1')
    assert load(p) == {'a': 1}
