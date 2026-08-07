from odoo import models, fields, _
from odoo.exceptions import UserError

class SaleApprovalRejectWizard(models.TransientModel):
    _name = 'sale.approval.reject.wizard'
    _description = 'Reject Sales Order Approval Wizard'

    order_id = fields.Many2one('sale.order', string='Sales Order', required=True, ondelete='cascade')
    reason = fields.Text(string='Rejection Reason', required=True)

    def action_confirm_rejection(self):
        self.ensure_one()
        order = self.order_id
        pending_lines = order.approval_line_ids.filtered(lambda l: l.state == 'pending')
        if not pending_lines:
            raise UserError(_("There are no pending approvals to reject."))

        current_line = pending_lines[0]
        if current_line.user_id != self.env.user and not self.env.is_admin():
            raise UserError(_("You are not authorized to reject stage '%s'.") % current_line.name)

        current_line.write({
            'state': 'rejected',
            'approval_date': fields.Datetime.now(),
            'notes': self.reason,
        })
        
        order.message_post(
            body=_("Sales Order approval rejected on stage <b>%s</b> by <b>%s</b>.<br/><b>Reason:</b> %s<br/>Order reset to draft.") % (
                current_line.name, 
                self.env.user.name, 
                self.reason
            )
        )
        
        order.approval_line_ids.unlink()
        order.write({'state': 'draft'})
        return {'type': 'ir.actions.act_window_close'}
