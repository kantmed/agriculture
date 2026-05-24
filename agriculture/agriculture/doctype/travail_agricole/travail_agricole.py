# Copyright (c) 2026, kantmed and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class TravailAgricole(Document):

    def on_submit(self):
        # Filtrer les lignes valides (avec un article)
        """
        valid_rows = [row for row in self.entrants if row.article]
        if not valid_rows:
                frappe.throw("Aucune ligne valide avec un article sélectionné.")

        stock_items=[]
        service_items=[]
        for entrant in self.intrants_agricoles:
                is_stock_item=frappe.db.get_value("Item",entrant.item_code,"is_stock_item")
                if is_stock_item:
                        stock_items.append(entrant)
                else :
                        service_items.append(entrant)
        """
        # creer_stock_entry(self)
        creer_facture_fournisseur(self)


def creer_stock_entry(self):

    stock_entry = frappe.new_doc("Stock Entry")

    stock_entry.stock_entry_type = "Material Issue"

    stock_entry.company = frappe.defaults.get_user_default("Company")

    stock_entry.remark = f"Travail Agricole : {self.name}"

    # -------------------------------------------------
    # Intrants agricoles
    # -------------------------------------------------

    for row in self.intrants_agricoles:

        if not row.item_code:
            continue

        stock_entry.append(
            "items",
            {
                "item_code": row.item_code,
                "qty": flt(row.quantite),
                "s_warehouse": row.warehouse,
            },
        )

    # -------------------------------------------------
    # Sauvegarde
    # -------------------------------------------------

    stock_entry.insert(ignore_permissions=True)

    stock_entry.submit()

    # -------------------------------------------------
    # Liaison
    # -------------------------------------------------

    self.db_set("stock_entry", stock_entry.name)

    frappe.msgprint(f"Stock Entry créé : " f"{stock_entry.name}")


# ---------------------------------------------------------
# Création Purchase Invoice
# ---------------------------------------------------------


def creer_facture_fournisseur(self):

    # ---------------------------------------------
    # Vérifications
    # ---------------------------------------------

    if not self.fournisseur:
        frappe.throw("Fournisseur obligatoire")
    if not self.cout_forfaitaire:
        return

    if not self.compte_charge:
        frappe.throw("Compte charge obligatoire")

    montant = flt(self.cout_forfaitaire)

    # ---------------------------------------------
    # Création facture fournisseur
    # ---------------------------------------------

    pi = frappe.new_doc("Purchase Invoice")

    pi.company = frappe.defaults.get_user_default("Company")

    pi.supplier = self.fournisseur

    pi.posting_date = frappe.utils.today()

    pi.bill_date = frappe.utils.today()

    pi.remarks = f"Travail Agricole : {self.name}"
    # ---------------------------------------------
    # Ligne comptable
    # ---------------------------------------------

    pi.append(
        "items",
        {
            "item_name": f"Travail Agricole {self.type_travail}",
            "qty": 1,
            "rate": montant,
            "amount": montant,
            "expense_account": self.compte_charge,
        },
    )

    # ---------------------------------------------
    # Sauvegarde
    # ---------------------------------------------

    pi.insert(ignore_permissions=True)
    pi.submit()

    # ---------------------------------------------
    # Liaison
    # ---------------------------------------------

    self.db_set("purchase_invoice", pi.name)

    frappe.msgprint(f"Purchase Invoice créée : " f"{pi.name}")


@frappe.whitelist()
def get_valuation_rate(item_code, warehouse):

    valuation_rate = frappe.db.get_value(
        "Bin", {"item_code": item_code, "warehouse": warehouse}, "valuation_rate"
    )

    return flt(valuation_rate or 0)



@frappe.whitelist()
def get_company_from_campagne(campagne):

    if not campagne:
        return None

    # ---------------------------------------------
    # Récupération ferme
    # ---------------------------------------------

    ferme = frappe.db.get_value(
        "Campagne",
        campagne,
        "ferme"
    )

    if not ferme:
        return None

    # ---------------------------------------------
    # Vérifier doctype cible
    # ---------------------------------------------

    doctype_ferme = frappe.get_meta(
        "Campagne"
    ).get_field("company").options
    print("######################### Doctype cible pour la société :", doctype_ferme)
    # ---------------------------------------------
    # Récupération société
    # ---------------------------------------------

    company = frappe.db.get_value(
        doctype_ferme,
        ferme,
		"company_name")

    return company