from odoo import models, fields, api, _
from odoo.exceptions import UserError

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    approval_line_ids = fields.One2many(
        'sale.approval.line', 
        'order_id', 
        string='Approval Lines'
    )
    need_my_approval = fields.Boolean(
        string='Need My Approval', 
        compute='_compute_need_my_approval'
    )
    dynamic_approval_state = fields.Char(
        string='Approval Status', 
        compute='_compute_dynamic_approval_state'
    )
    is_approval_completed = fields.Boolean(
        string='Approval Completed', 
        compute='_compute_is_approval_completed', 
        store=True
    )

    @api.depends('approval_line_ids', 'approval_line_ids.state')
    def _compute_is_approval_completed(self):
        for rec in self:
            if not rec.approval_line_ids:
                rec.is_approval_completed = True
            else:
                rec.is_approval_completed = all(
                    line.state == 'approved' for line in rec.approval_line_ids
                )

    def _compute_need_my_approval(self):
        current_user = self.env.user
        for rec in self:
            rec.need_my_approval = False
            pending_lines = rec.approval_line_ids.filtered(lambda l: l.state == 'pending')
            if pending_lines:
                active_step = pending_lines[0]
                if active_step.user_id == current_user or self.env.is_admin():
                    rec.need_my_approval = True

    def _compute_dynamic_approval_state(self):
        for rec in self:
            if not rec.approval_line_ids:
                rec.dynamic_approval_state = ""
            elif any(line.state == 'rejected' for line in rec.approval_line_ids):
                rejected_line = rec.approval_line_ids.filtered(lambda l: l.state == 'rejected')[0]
                rec.dynamic_approval_state = _("Rejected by %s") % rejected_line.user_id.name
            elif rec.is_approval_completed:
                rec.dynamic_approval_state = _("All Approved")
            else:
                pending_lines = rec.approval_line_ids.filtered(lambda l: l.state == 'pending')
                if pending_lines:
                    current = pending_lines[0]
                    rec.dynamic_approval_state = _("Waiting for %s (%s)") % (current.name, current.user_id.name)
                else:
                    rec.dynamic_approval_state = ""

    def _generate_approval_lines(self):
        self.ensure_one()
        self.approval_line_ids.unlink()
        
        steps = []

        # 1. Fetch Approval By Amount rules
        amount_rules = self.env['sale.approval.rule'].search([
            ('active', '=', True),
            ('min_amount', '<=', self.amount_total),
            '|',
            ('company_id', '=', False),
            ('company_id', '=', self.company_id.id),
        ], order='sequence, id')
        
        for rule in amount_rules:
            steps.append({
                'sequence': rule.sequence,
                'name': rule.name,
                'user_id': rule.user_id.id,
            })

        # 2. Fetch Approval By Sales Teams rules
        if self.team_id:
            team_rules = self.env['sale.approval.team.rule'].search([
                ('active', '=', True),
                ('team_id', '=', self.team_id.id),
                '|',
                ('company_id', '=', False),
                ('company_id', '=', self.company_id.id),
            ])
            for tr in team_rules:
                for line in tr.line_ids:
                    if line.min_amount <= self.amount_total:
                        steps.append({
                            'sequence': line.sequence,
                            'name': line.name,
                            'user_id': line.user_id.id,
                        })

        # Sort steps by sequence
        steps.sort(key=lambda s: (s['sequence'], s['name']))

        lines_data = []
        seen = set()
        for step in steps:
            key = (step['sequence'], step['name'], step['user_id'])
            if key not in seen:
                seen.add(key)
                lines_data.append((0, 0, {
                    'name': step['name'],
                    'user_id': step['user_id'],
                    'sequence': step['sequence'],
                    'state': 'pending',
                }))
        if lines_data:
            self.write({'approval_line_ids': lines_data})

    def action_confirm(self):
        for order in self:
            if not order.approval_line_ids:
                order._generate_approval_lines()

            if order.approval_line_ids and not order.is_approval_completed:
                pending_lines = order.approval_line_ids.filtered(lambda l: l.state == 'pending')
                if pending_lines:
                    first_pending = pending_lines[0]
                    order.message_post(
                        body=_("<b>Approval Matrix Required:</b> Waiting for approval stage <b>%s</b> (%s).") % (first_pending.name, first_pending.user_id.name)
                    )

        orders_to_confirm = self.filtered(lambda o: o.is_approval_completed)
        if orders_to_confirm:
            return super(SaleOrder, orders_to_confirm).action_confirm()
        return True

    def action_dynamic_approve(self):
        for order in self:
            pending_lines = order.approval_line_ids.filtered(lambda l: l.state == 'pending')
            if not pending_lines:
                raise UserError(_("There are no pending approvals for this order."))
            
            current_line = pending_lines[0]
            if current_line.user_id != self.env.user and not self.env.is_admin():
                raise UserError(_("You are not authorized to approve stage '%s'.") % current_line.name)

            current_line.write({
                'state': 'approved',
                'approval_date': fields.Datetime.now(),
            })
            order.message_post(
                body=_("Stage <b>%s</b> approved by <b>%s</b>.") % (current_line.name, self.env.user.name)
            )

            if order.is_approval_completed:
                order.message_post(
                    body=_("All approval stages completed! Confirming Sales Order...")
                )
                super(SaleOrder, order).action_confirm()

    def action_dynamic_reject(self):
        self.ensure_one()
        pending_lines = self.approval_line_ids.filtered(lambda l: l.state == 'pending')
        if not pending_lines:
            raise UserError(_("There are no pending approvals to reject."))

        current_line = pending_lines[0]
        if current_line.user_id != self.env.user and not self.env.is_admin():
            raise UserError(_("You are not authorized to reject stage '%s'.") % current_line.name)

        return {
            'name': _('Reject Approval'),
            'type': 'ir.actions.act_window',
            'res_model': 'sale.approval.reject.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_order_id': self.id,
            }
        }
