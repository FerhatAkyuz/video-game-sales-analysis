import json

from vgsales.__main__ import main
from vgsales.pipeline import run_all


def test_pipeline_writes_reports(tmp_path, monkeypatch):
    res = run_all(out_figures=tmp_path / "fig", out_reports=tmp_path / "rep", make_figures=False)
    assert (tmp_path / "rep" / "results.json").exists()
    report = (tmp_path / "rep" / "rapor.md").read_text(encoding="utf-8")
    assert "Hipotez testleri" in report and "H6" in report
    loaded = json.loads((tmp_path / "rep" / "results.json").read_text(encoding="utf-8"))
    assert loaded["data_quality"]["rows"] == res["data_quality"]["rows"] == 16598
    assert loaded["hit_model"]["best_metrics"]["roc_auc"] > 0.85


def test_cli_help(capsys):
    try:
        main(["--help"])
    except SystemExit as e:
        assert e.code == 0
    assert "download" in capsys.readouterr().out


def test_cli_summary_and_predict(capsys):
    assert main(["summary"]) == 0
    assert "H1" in capsys.readouterr().out
    assert main(["predict", "Grand Theft Auto V"]) == 0
    assert "hit olasılığı" in capsys.readouterr().out
