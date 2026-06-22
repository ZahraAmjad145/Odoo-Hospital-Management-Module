from odoo import models, fields
import logging

_logger = logging.getLogger(__name__)


class OdooQuery(models.Model):
    _name = "odoo.query"
    _description = "Odoo SQL Query Executor"

    POSTGRES_HELP = """-- Examples of PostgreSQL Queries:
SELECT * FROM res_users;
SELECT name FROM res_partner WHERE is_company = TRUE;
UPDATE res_partner SET name = 'Test' WHERE id = 1;
DELETE FROM res_users WHERE id = 5;
SELECT name, email FROM res_users ORDER BY create_date DESC;
SELECT c.name, o.amount_total
FROM res_partner c
JOIN sale_order o ON o.partner_id = c.id;
SELECT country_id, COUNT(*) FROM res_partner GROUP BY country_id;
"""

    query = fields.Text(string='Query to Execute')
    result = fields.Text(string='Result')
    help_text = fields.Text(string='Help', default=POSTGRES_HELP, readonly=True)

    def action_execute(self):
        try:
            self.env.cr.execute(self.query)
            if self.env.cr.description:
                rows = self.env.cr.fetchall()
                col_names = [desc[0] for desc in self.env.cr.description]
                formatted_rows = [dict(zip(col_names, row)) for row in rows]
                self.result = "\n".join(str(row) for row in formatted_rows)
            else:
                self.result = "Query executed successfully."
        except Exception as e:
            _logger.error("Query Execution Error: %s", e)
            self.result = f"Error: {str(e)}"

    def action_clear(self):
        self.query = ""
        self.result = ""
