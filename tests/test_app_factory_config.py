"""App factory, template filters, context processors, and error handler tests."""
from app import create_app


def test_app_factory_filters_and_404_page(app, client):
    assert app.config["TESTING"] is True
    assert "format_date" in app.jinja_env.filters
    assert "time_ago" in app.jinja_env.filters
    res_404 = client.get("/nonexistent-route-skillproof")
    assert res_404.status_code == 404
    prod = create_app("testing")
    assert prod.config["WTF_CSRF_ENABLED"] is False


def test_context_globals_rendered_on_index(client):
    res = client.get("/")
    assert res.status_code == 200 and b"SkillProof" in res.data
