{
    'name': 'Sale Dynamic Approval',
    'version': '19.0.1.0.0',
    'category': 'Sales/Sales',
    'summary': 'Multi-Level Dynamic Approval Matrix for Sales Orders',
    'description': """
Sales Dynamic Multi-Level Approval Matrix
=========================================
This module adds a Multi-Level Dynamic Approval Matrix feature to Sales Orders (sale.order).
Approval rules can be configured based on Sales Teams (team_id), minimum total amount (min_amount), and sequence.
    """,
    'author': 'Antigravity AI',
    'website': 'https://www.odoo.com',
    'depends': ['sale'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'wizard/sale_approval_reject_wizard_views.xml',
        'views/sale_approval_rule_views.xml',
        'views/sale_approval_team_rule_views.xml',
        'views/sale_order_views.xml',
        'views/menu_views.xml',
    ],
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
