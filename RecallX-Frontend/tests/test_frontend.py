from pathlib import Path

import api_client
import frontend.settings as settings
from streamlit.testing.v1 import AppTest


def _app_test():
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    return AppTest.from_file(app_path, default_timeout=30)


def test_all_navigation_sections_render_without_backend(monkeypatch):
    monkeypatch.setattr(api_client, "API_BASE_URL", "http://127.0.0.1:1")
    pages = [
        "Dashboard",
        "Customers",
        "AI Chat",
        "Customer Memory",
        "AI Insights",
        "Settings",
        "Document Library",
    ]
    app = _app_test().run()
    for page in pages:
        app.session_state["page"] = page
        app.run()
        assert not app.exception, f"{page} raised a Streamlit exception"


def test_offline_chat_stays_customer_scoped_and_can_be_cleared(monkeypatch):
    monkeypatch.setattr(api_client, "API_BASE_URL", "http://127.0.0.1:1")
    app = _app_test()
    app.session_state["page"] = "AI Chat"
    app.run()

    app.selectbox[0].select("RX-2087").run()
    prompt = "Can you help me with my order?"
    app.text_input[0].set_value(prompt)
    app.button[0].click().run()
    assert prompt in "\n".join(element.value for element in app.markdown)
    assert "Simulated demo response:" in "\n".join(
        element.value for element in app.markdown
    )
    assert not app.exception

    app.selectbox[0].select("RX-1042").run()
    assert prompt not in "\n".join(element.value for element in app.markdown)
    app.selectbox[0].select("RX-2087").run()
    assert prompt in "\n".join(element.value for element in app.markdown)

    app.button[1].click().run()
    assert "A fresh conversation" in "\n".join(
        element.value for element in app.markdown
    )


def test_settings_reset_requires_confirmation_and_restores_preferences(monkeypatch):
    monkeypatch.setattr(api_client, "API_BASE_URL", "http://127.0.0.1:1")
    reset_calls = []
    monkeypatch.setattr(
        settings,
        "api_post",
        lambda path, json: reset_calls.append((path, json)),
    )
    app = _app_test()
    app.session_state["page"] = "Settings"
    app.run()
    reset_button = next(button for button in app.button if button.label == "Clear demo data")
    assert reset_button.disabled

    app.checkbox[0].check().run()
    reset_button = next(button for button in app.button if button.label == "Clear demo data")
    assert not reset_button.disabled
    reset_button.click().run()

    assert reset_calls == [("/admin/reset-demo-data", {"confirm": True})]
    assert not app.exception
    assert any("Demo data has been restored" in item.value for item in app.success)
