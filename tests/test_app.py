import tempfile
import unittest
from pathlib import Path

from app import create_app
from extensions import db
from models import Doador, Livro, SolicitacaoDoacao


class DonationAppTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_uri = f"sqlite:///{Path(self.temp_dir.name) / 'test.db'}"
        self.config = {
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
            "SECRET_KEY": "test-key",
            "SQLALCHEMY_DATABASE_URI": self.database_uri,
        }
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_application_has_at_least_five_routes(self):
        rules = {
            rule.rule
            for rule in self.app.url_map.iter_rules()
            if rule.endpoint != "static"
        }
        self.assertGreaterEqual(len(rules), 5)

    def test_application_initialization_is_logged_without_secrets(self):
        with self.assertLogs("app", level="INFO") as captured:
            configured_app = create_app(self.config)

        logs = "\n".join(captured.output)
        self.assertIn("Application initialized", logs)
        self.assertNotIn(self.config["SECRET_KEY"], logs)
        self.assertEqual(
            configured_app.config["SECRET_KEY"], self.config["SECRET_KEY"]
        )

    def test_wsgi_module_exposes_flask_application(self):
        from wsgi import application

        self.assertTrue(callable(application))

    def test_donation_logging_omits_contact_information(self):
        email = "private-contact@example.com"
        with self.assertLogs("app", level="INFO") as captured:
            response = self.client.post(
                "/doar",
                data={
                    "titulo": "Livro de teste",
                    "autor": "Autora de teste",
                    "categoria": "romance",
                    "nome": "Pessoa doadora",
                    "email": email,
                    "telefone": "11999999999",
                },
            )

        self.assertEqual(response.status_code, 302)
        logs = "\n".join(captured.output)
        self.assertIn("Donation created", logs)
        self.assertNotIn(email, logs)
        self.assertNotIn("11999999999", logs)

    def test_unhandled_exception_is_logged_without_exception_contents(self):
        secret_value = "do-not-log-this-value"

        def fail():
            raise RuntimeError(secret_value)

        self.app.add_url_rule("/test-error", "test_error", fail)
        self.app.config["PROPAGATE_EXCEPTIONS"] = False
        with self.assertLogs("app", level="ERROR") as captured:
            response = self.client.get("/test-error")

        logs = "\n".join(captured.output)
        self.assertEqual(response.status_code, 500)
        self.assertIn("RuntimeError", logs)
        self.assertNotIn(secret_value, logs)
        self.assertNotIn("Traceback", logs)

    def test_main_pages_render_successfully(self):
        for path in ("/", "/livros", "/doar", "/sobre"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

    def test_donation_with_invalid_contact_email_returns_400(self):
        response = self.client.post(
            "/doar",
            data={
                "titulo": "Livro de teste",
                "autor": "Autora de teste",
                "categoria": "romance",
                "nome": "Pessoa doadora",
                "email": "email-invalido",
                "telefone": "",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_donation_persists_after_recreating_the_app(self):
        response = self.client.post(
            "/doar",
            data={
                "titulo": "A cidade e as serras",
                "autor": "Eça de Queirós",
                "categoria": "romance",
                "nome": "Ana Leitura",
                "email": "ana@example.com",
                "telefone": "",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)

        restarted_app = create_app(self.config)
        response_after_restart = restarted_app.test_client().get("/livros")
        self.assertIn("A cidade e as serras".encode(), response_after_restart.data)

    def test_request_is_persisted_and_book_is_no_longer_listed_as_available(self):
        with self.app.app_context():
            donor = Doador(nome="Pessoa doadora", email="doadora@example.com")
            book = Livro(
                titulo="Livro de teste",
                autor="Autora",
                categoria="Ficção",
                doador=donor,
            )
            db.session.add_all([donor, book])
            db.session.commit()
            book_id = book.id

        response = self.client.post(
            f"/livros/{book_id}/solicitar",
            data={
                "nome": "Pessoa leitora",
                "email": "leitora@example.com",
                "mensagem": "Tenho interesse.",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            self.assertEqual(SolicitacaoDoacao.query.count(), 1)
            self.assertEqual(db.session.get(Livro, book_id).status, "solicitado")

        response = self.client.get("/livros")
        self.assertNotIn("Livro de teste".encode(), response.data)


if __name__ == "__main__":
    unittest.main()
