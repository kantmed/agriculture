# Copyright (c) 2026, kantmed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Recolte(Document):
	pass


@frappe.whitelist()
def get_surface_campagne(campagne):

    parcelle = frappe.db.get_value(
        "Campagne",
        campagne,
        "parcelle"
    )

    if not parcelle:
        return 0

    surface = frappe.db.get_value(
        "Parcelle",
        parcelle,
        "surface"
    )

    return surface or 0