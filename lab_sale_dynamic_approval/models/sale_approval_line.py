from odoo import models, fields

class SaleApprovalLine(models.Model):
    _name = 'sale.approval.line'
    _description = 'Sales Order Approval Line'
    _order = 'sequence, id'

    order_id = fields.Many2one('sale.order', string='Sales Order', required=True, ondelete='cascade')
    name = fields.Char(string='Stage Name', required=True)
    user_id = fields.Many2one('res.users', string='Approver', required=True)
    sequence = fields.Integer(string='Sequence', default=10)
    state = fields.Selection([
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], string='Status', default='pending', required=True)
    approval_date = fields.Datetime(string='Approval Date')
    notes = fields.Text(string='Notes / Reason')




