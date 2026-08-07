from odoo import models, fields, api

class SaleApprovalRule(models.Model):
    _name = 'sale.approval.rule'
    _description = 'Sales Approval Rule'
    _order = 'sequence, id'

    name = fields.Char(string='Stage Name', required=True)
    sequence = fields.Integer(string='Sequence', default=10)
    user_id = fields.Many2one('res.users', string='Approver', required=True)
    team_id = fields.Many2one('crm.team', string='Sales Team')
    company_id = fields.Many2one(
        'res.company', 
        string='Company', 
        default=lambda self: self.env.company
    )
    currency_id = fields.Many2one(
        'res.currency', 
        related='company_id.currency_id', 
        string='Currency', 
        readonly=True
    )
    min_amount = fields.Monetary(
        string='Minimum Total Amount', 
        currency_field='currency_id', 
        default=0.0
    )
    active = fields.Boolean(string='Active', default=True)
