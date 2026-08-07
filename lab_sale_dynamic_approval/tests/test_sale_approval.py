from odoo.tests.common import TransactionCase

class TestSaleApproval(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.team_a = cls.env['crm.team'].create({'name': 'Sales Team A'})
        cls.team_b = cls.env['crm.team'].create({'name': 'Sales Team B'})

        cls.user_a = cls.env['res.users'].create({
            'name': 'Approver A',
            'login': 'approver_a',
            'email': 'approver_a@test.com',
        })
        cls.user_b = cls.env['res.users'].create({
            'name': 'Approver B',
            'login': 'approver_b',
            'email': 'approver_b@test.com',
        })
        cls.user_general = cls.env['res.users'].create({
            'name': 'Approver General',
            'login': 'approver_general',
            'email': 'approver_general@test.com',
        })

        # Amount Rule
        cls.rule_amount = cls.env['sale.approval.rule'].create({
            'name': 'General Amount Approval',
            'user_id': cls.user_general.id,
            'sequence': 30,
            'min_amount': 1000.0,
        })

        # Team Rule for Team A (with sequential lines)
        cls.team_rule_a = cls.env['sale.approval.team.rule'].create({
            'team_id': cls.team_a.id,
            'line_ids': [
                (0, 0, {
                    'name': 'Team A Manager Approval',
                    'user_id': cls.user_a.id,
                    'sequence': 10,
                    'min_amount': 0.0,
                })
            ]
        })

        # Team Rule for Team B (with sequential lines)
        cls.team_rule_b = cls.env['sale.approval.team.rule'].create({
            'team_id': cls.team_b.id,
            'line_ids': [
                (0, 0, {
                    'name': 'Team B Lead Approval',
                    'user_id': cls.user_b.id,
                    'sequence': 10,
                    'min_amount': 0.0,
                })
            ]
        })

    def test_approval_lines_team_a(self):
        partner = self.env['res.partner'].create({'name': 'Test Partner'})
        order = self.env['sale.order'].create({
            'partner_id': partner.id,
            'team_id': self.team_a.id,
        })
        order.amount_total = 500.0
        order._generate_approval_lines()
        approvers = order.approval_line_ids.mapped('user_id')
        self.assertIn(self.user_a, approvers)
        self.assertNotIn(self.user_b, approvers)
        self.assertNotIn(self.user_general, approvers)

    def test_approval_lines_team_b_with_amount(self):
        partner = self.env['res.partner'].create({'name': 'Test Partner'})
        order = self.env['sale.order'].create({
            'partner_id': partner.id,
            'team_id': self.team_b.id,
        })
        order.amount_total = 1500.0
        order._generate_approval_lines()
        approvers = order.approval_line_ids.mapped('user_id')
        self.assertNotIn(self.user_a, approvers)
        self.assertIn(self.user_b, approvers)
        self.assertIn(self.user_general, approvers)
