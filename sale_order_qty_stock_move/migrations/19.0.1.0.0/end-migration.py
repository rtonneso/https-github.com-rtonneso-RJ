"""Database clean-up after the Odoo 17 -> 19 upgrade.

Runs once, when this module is updated from 17.0.x to 19.0.1.0.0.
Each fix is idempotent and logged to the server log and to ir.logging.
"""

import logging

_logger = logging.getLogger(__name__)

# Groups removed in Odoo 18/19 that Studio views may still reference.
# "Advanced Pricelists" no longer exists; every pricelist is now covered by
# "Basic Pricelists" (product.group_product_pricelist).
GROUP_REPLACEMENTS = {
    "product.group_sale_pricelist": "product.group_product_pricelist",
}


def _log(env, name, message):
    _logger.info("%s\n%s", name, message)
    env["ir.logging"].create(
        {
            "name": name,
            "type": "server",
            "level": "INFO",
            "dbname": env.cr.dbname,
            "message": message,
            "func": "migrate",
            "path": __name__,
            "line": "0",
        }
    )


def fix_removed_groups(env):
    cr = env.cr
    changed = []
    for old, new in GROUP_REPLACEMENTS.items():
        cr.execute(
            """
            UPDATE ir_ui_view
               SET arch_db = replace(arch_db::text, %s, %s)::jsonb
             WHERE arch_db::text LIKE %s
         RETURNING id, name
            """,
            [old, new, f"%{old}%"],
        )
        changed += [f"- {vid} {vname}: {old} -> {new}" for vid, vname in cr.fetchall()]
    if changed:
        env.invalidate_all()
        _log(env, "UPGRADE: Replaced removed groups in views", "\n".join(changed))


def migrate(cr, version):
    from odoo import SUPERUSER_ID, api

    env = api.Environment(cr, SUPERUSER_ID, {})
    fix_removed_groups(env)
