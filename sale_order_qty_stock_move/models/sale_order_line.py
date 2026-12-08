from datetime import timedelta

from odoo import models


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def write(self, vals):
        res = super().write(vals)
        if "customer_lead" in vals:
            for line in self:
                if line.state == "sale" and not line.order_id.commitment_date:
                    line.move_ids.date_deadline = line.order_id.date_order + timedelta(
                        days=line.customer_lead or 0.0
                    )
        return res
