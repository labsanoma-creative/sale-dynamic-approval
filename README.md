# Sales Dynamic Multi-Level Approval Matrix (Odoo 19)

[![Odoo Version](https://img.shields.io/badge/Odoo-19.0-blue.svg)](https://www.odoo.com/)
[![License: LGPL-3](https://img.shields.io/badge/License-LGPL--3-green.svg)](https://www.gnu.org/licenses/lgpl-3.0.en.html)
[![Category](https://img.shields.io/badge/Category-Sales%2FSales-orange.svg)](https://apps.odoo.com/)

A powerful, dynamic multi-level approval management system for **Odoo 19 Sales Orders**. Enforce strict governance, prevent unauthorized discounts or high-value orders from being confirmed without proper managerial authorization, and automate multi-tiered approval workflows based on order amounts and sales teams.

---

## 🌟 Overview

In modern business environments, sales managers and executives need full control over high-value sales orders, custom pricing, and team-specific compliance rules. 

**Sales Dynamic Multi-Level Approval** adds an flexible, multi-tiered approval matrix to Odoo 19 Sales Orders. When a user confirms a Sales Order, the system automatically evaluates approval rules based on order total amounts and sales team assignments, building a sequential approval pipeline before the order can be officially confirmed.

---

## ✨ Key Features

- 🎯 **Amount-Based Approval Matrix**: Set minimum total amount thresholds for global approval rules.
- 👥 **Sales Team Specific Approval Rules**: Define custom multi-stage approval sequences for individual Sales Teams.
- 🔄 **Sequential Multi-Level Approvals**: Enforces strict step-by-step approvals according to defined sequence numbers.
- ⚡ **Dynamic Approver Action Buttons**: The `Approve` and `Reject` buttons appear dynamically *only* for the assigned approver of the current pending stage (or System Administrator).
- 💬 **Interactive Rejection Wizard**: Requiring approvers to submit a detailed rejection reason. Automatically logs the reason in Chatter and resets the order to `Draft`.
- 📜 **Full Chatter Audit Trail**: Every approval, rejection, timestamp, and approver identity is logged in the Chatter for complete compliance auditing.
- 🏢 **Multi-Company & Multi-Currency Compatible**: Rules adapt seamlessly across multi-company structures and standard company currencies.
- 🌐 **Odoo 19 Ready**: Optimized for Odoo 19 Community and Enterprise editions with modern OWL UI standards.

---

## 🚀 How It Works

```
  +-----------------------+
  |  Create Sales Order   |
  +-----------+-----------+
              |
              v
  +-----------------------+
  |  Click "Confirm"      |
  +-----------+-----------+
              |
              v
  +-----------------------+
  | System Generates      |
  | Approval Matrix       |
  +-----------+-----------+
              |
      +-------+-------+
      |               |
      v               v
 [Rule Matches?]    [No Rules Match]
      |               |
      v               v
  Stage Pending    Order Confirmed
      |
      +------> Approver Reviews
                 |
        +--------+--------+
        |                 |
        v                 v
    [Approve]          [Reject]
        |                 |
  Next Stage?             v
  Yes -> Loop      Enter Reason Wizard
  No  -> Confirmed Reset to Draft
```

### 1. Rule Configuration
- Define global rules under **Sales > Configuration > Approval Matrix > Approval Rules**.
- Define team-specific multi-step rules under **Sales > Configuration > Approval Matrix > Sales Team Approval Rules**.

### 2. Order Submission
- When a salesperson clicks **Confirm**, the system searches for applicable rules matching the order's total amount (`amount_total`) and Sales Team (`team_id`).
- If matching rules are found, approval lines are generated with status `Pending`, and the order remains in `Quotation` state.

### 3. Approval / Rejection Execution
- **Approval**: The assigned approver sees an alert banner on the Sales Order form along with **Approve** and **Reject** buttons. Upon approval, the status updates, logged in Chatter, and moves to the next sequence stage. Once all stages are approved, the order automatically transfers to `Sales Order` (`sale`).
- **Rejection**: If an approver clicks **Reject**, a modal dialog prompts for the rejection reason. Upon submission, approval lines are cleared, reason is recorded in Chatter, and order returns to `Draft` for modification.

---

## 🛠️ Configuration Guide

1. Go to **Sales > Configuration > Approval Matrix > Approval Rules**.
   - Click **Create**.
   - Enter **Stage Name** (e.g., *Sales Manager Approval*, *CFO Approval*).
   - Assign the designated **Approver** (User).
   - Set **Sequence** (lower numbers execute first).
   - Set **Minimum Total Amount** threshold.

2. Go to **Sales > Configuration > Approval Matrix > Sales Team Approval Rules**.
   - Select a **Sales Team** (e.g., *Direct Sales*, *Europe Sales*).
   - Add approval sequence lines specifying Stage Name, Approver, Sequence, and Minimum Total Amount.

---

## 🔒 Technical Specifications

- **Module Name**: `lab_sale_dynamic_approval`
- **Odoo Version**: 19.0
- **Category**: Sales / Sales
- **Dependencies**: `sale`
- **License**: LGPL-3
- **Data Architecture**:
  - `sale.approval.rule`: Global amount-based approval rules.
  - `sale.approval.team.rule` & `sale.approval.team.line`: Team-specific approval matrices.
  - `sale.approval.line`: Live approval tracking line per Sales Order.
  - `sale.approval.reject.wizard`: Rejection reason handling wizard.

---

## 🧪 Unit Tests

This module includes complete automated unit tests covering rule generation, multi-stage sequential approval execution, security access rights, and rejection workflows.

To run the tests:
```bash
odoo-bin -c /path/to/odoo.conf -i lab_sale_dynamic_approval --test-enable --stop-after-init
```

---

## 📄 License

This module is licensed under the **GNU Lesser General Public License v3.0 (LGPL-3)**.

---

## 📞 Support & Contributions

For questions, feature requests, or bug reports, please contact:
- **Author**: Antigravity AI
- **Website**: [https://www.odoo.com](https://www.odoo.com)
