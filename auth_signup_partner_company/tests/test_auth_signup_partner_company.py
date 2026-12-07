# Copyright 2023 Quartile Limited
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo.tests.common import TransactionCase


class TestAuthSignupPartnerCompany(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company_1 = cls.env.company
        cls.company_2 = cls.env["res.company"].create({"name": "company 2"})

    def _assert_company(self, login, company):
        user = self.env["res.users"].search([("login", "=", login)])
        self.assertEqual(user.company_id, company)
        self.assertEqual(user.company_ids, company)
        self.assertEqual(user.partner_id.company_id, company)

    def test_auth_signup_company(self):
        # Patched rather than set via ir.config_parameter: website overrides the scope.
        with patch.object(
            type(self.env["res.users"]),
            "_get_signup_invitation_scope",
            return_value="b2c",
        ):
            self.env["res.users"].signup(
                {"name": "test 1", "login": "test1@example.com", "password": "12345678"}
            )
            self._assert_company("test1@example.com", self.company_1)
            self.env.company = self.company_2
            self.env["res.users"].signup(
                {"name": "test 2", "login": "test2@example.com", "password": "12345678"}
            )
            self._assert_company("test2@example.com", self.company_2)

    def test_auth_signup_company_invited(self):
        """The signup company wins over the invited partner's company."""
        partner = self.env["res.partner"].create(
            {
                "name": "test 3",
                "email": "test3@example.com",
                "company_id": self.company_1.id,
            }
        )
        partner.signup_prepare()
        self.env.company = self.company_2
        self.env["res.users"].signup(
            {"login": "test3@example.com", "password": "12345678"},
            token=partner.signup_token,
        )
        self._assert_company("test3@example.com", self.company_2)
