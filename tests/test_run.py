import os
os.environ["DM_MODE"] = "mock"
os.environ["DATABASE_URL"] = "sqlite:///./test_run.db"
os.environ["SENDING_DOMAINS"] = "mail.test.com"

from deliverability.run import execute_run, summarize_run


def test_run_produces_placements():
    run_id = execute_run()
    summary = summarize_run(run_id)
    assert summary["run_id"] == run_id
    assert "mock" in summary["by_esp"]
    assert summary["by_esp"]["mock"]["inbox"] >= 1
