# Copyright (c) 2026, kantmed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Campagne(Document):

	def before_load(self):
		print("################################# Before Load: ", self.name)
		self.cout_total_charges = frappe.db.sql("""

            SELECT
                SUM(cout_forfaitaire)

            FROM `tabTravail Agricole`

            WHERE
                campagne = %s
                AND docstatus = 1

        """, (self.name)) or 10