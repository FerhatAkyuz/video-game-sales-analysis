import matplotlib

matplotlib.use("Agg")

from vgsales import viz as V  # noqa: E402


def test_turkish_number_format():
    assert V.tr_num(1234567.891, 2) == "1.234.567,89"
    assert V.tr_pct(0.25) == "%25"
    assert V.tr_pct(0.0531, 1) == "%5,3"


def test_figures_render(tmp_path, df):
    from vgsales.pipeline import compute, figures
    paths = figures(compute(df), tmp_path)
    assert len(paths) == 12
    assert all(p.stat().st_size > 30_000 for p in paths)
