from odoo import models, fields, api

class SaleApprovalTeamRule(models.Model):
    _name = 'sale.approval.team.rule'
    _description = 'Sales Team Approval Rule'
    _rec_name = 'team_id'

    team_id = fields.Many2one(
        'crm.team', 
        string='Sales Team', 
        required=True,
        ondelete='cascade'
    )
    company_id = fields.Many2one(
        'res.company', 
        string='Company', 
        default=lambda self: self.env.company
    )
    active = fields.Boolean(string='Active', default=True)
    line_ids = fields.One2many(
        'sale.approval.team.line', 
        'team_rule_id', 
        string='Approval Sequence', 
        copy=True
    )

    _sql_constraints = [
        ('team_company_uniq', 'unique(team_id, company_id)', 'An approval rule for this Sales Team already exists for this company!')
    ]


class SaleApprovalTeamLine(models.Model):
    _name = 'sale.approval.team.line'
    _description = 'Sales Team Approval Line'
    _order = 'sequence, id'

    team_rule_id = fields.Many2one(
        'sale.approval.team.rule', 
        string='Team Rule', 
        required=True, 
        ondelete='cascade'
    )
    sequence = fields.Integer(string='Sequence', default=10)
    name = fields.Char(string='Stage Name', required=True)
    user_id = fields.Many2one('res.users', string='Approver', required=True)
    company_id = fields.Many2one(
        'res.company', 
        related='team_rule_id.company_id', 
        store=True, 
        readonly=True
    )
    currency_id = fields.Many2one(
        'res.currency', 
        related='company_id.currency_id', 
        readonly=True
    )
    min_amount = fields.Monetary(
        string='Minimum Total Amount', 
        currency_field='currency_id', 
        default=0.0
    )
