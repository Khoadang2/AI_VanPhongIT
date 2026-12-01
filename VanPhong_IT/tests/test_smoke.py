"""Kiểm thử nhanh, không cần mạng hay khóa API. Chạy: pytest -q"""
import paths
import agents
import routing
import style_rules
import workflow


def test_paths_exist():
    assert paths.OFFICE_DIR.is_dir() and (paths.ROOT_DIR / "server.py").is_file()
    assert (paths.WEB_DIR / "index.html").is_file()


def test_agents_consistent():
    assert set(agents.AGENTS) == set(agents.KIND)
    assert set(agents.AGENTS) <= set(agents.STAGE_OF)      # STAGE_OF có thêm dieu_phoi


def test_routing_keywords_not_greedy():
    # "những" bỏ dấu thành "nhung": không được đẩy việc thường sang firmware
    assert routing.best_for("viết báo cáo những việc đã làm", "")[0] != "firmware"
    assert routing.resolve_agent("Dũng") == "backend"


def test_style_lint():
    bad = style_rules.lint("Hơn nữa, hệ thống đóng vai trò then chốt, không chỉ nhanh mà còn mạnh mẽ.")
    assert bad and style_rules.lint("Hàm parse trả None khi chuỗi rỗng.") == []


def test_workflow_board():
    ev = []
    workflow.time.sleep = lambda s: None
    workflow.simulate(lambda t, **d: ev.append({"time": "0", "type": t, "sim": True, **d}), 4)
    t = workflow.build_board(ev)["tasks"][0]
    assert t["status"] == "done" and t["progress"] == 100 and t["reworks"] == 1
