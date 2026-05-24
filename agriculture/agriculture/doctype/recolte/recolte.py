# Copyright (c) 2026, kantmed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Recolte(Document):

    def validate(self):

        verifier_pourcentage(self)

        recalculer_couts_produits(self)

    def on_submit(self):

        creer_stock_entry(self)


# =========================================================
# Vérification pourcentage
# =========================================================


def verifier_pourcentage(doc):

    total = sum([row.pourcentage_cout or 0 for row in doc.produits_recoltes])

    if round(total, 2) != 100:

        frappe.throw(
            f"Le total des pourcentages doit être 100%. " f"Valeur actuelle : {total}"
        )


# =========================================================
# Charges totales campagne
# =========================================================


def get_charges_totales(campagne):

    # =====================================================
    # Coût forfaitaire
    # =====================================================

    cout_forfaitaire = (
        frappe.db.sql(
            """

        SELECT

            SUM(cout_forfaitaire)

        FROM `tabTravail Agricole`

        WHERE campagne=%s
        AND docstatus=1

    """,
            campagne,
        )[0][0]
        or 0
    )

    # =====================================================
    # Coût intrants agricoles
    # =====================================================

    cout_intrants = (
        frappe.db.sql(
            """

        SELECT

            SUM(

                ia.quantite
                *
                ia.cout_unitaire

            )

        FROM `tabIntrants Agricoles` ia

        INNER JOIN `tabTravail Agricole` ta

            ON ta.name = ia.parent

        WHERE ta.campagne=%s
        AND ta.docstatus=1

    """,
            campagne,
        )[0][0]
        or 0
    )

    return cout_forfaitaire + cout_intrants


# =========================================================
# Recalcul coûts produits
# =========================================================


def recalculer_couts_produits(doc):

    charges_totales = get_charges_totales(doc.campagne)

    for row in doc.produits_recoltes:

        # =================================================
        # Valeur affectée au produit
        # =================================================

        valeur_produit = charges_totales * (row.pourcentage_cout or 0) / 100

        # =================================================
        # Sécurité
        # =================================================

        if not row.quantite:

            row.cout_unitaire = 0

            row.valeur_totale = 0

            continue

        # =================================================
        # Calcul coût unitaire
        # =================================================

        cout_unitaire = valeur_produit / row.quantite

        # =================================================
        # Affectation
        # =================================================

        row.cout_unitaire = round(cout_unitaire, 2)

        row.valeur_totale = round(valeur_produit, 2)


# =========================================================
# Stock Entry ERPNext
# =========================================================


def creer_stock_entry(doc):

    stock_entry = frappe.new_doc("Stock Entry")

    stock_entry.stock_entry_type = "Material Receipt"

    company = get_company_from_campagne(doc.campagne)

    stock_entry.company = company

    stock_entry.posting_date = doc.date_fin

    # =====================================================
    # Produits récoltés
    # =====================================================

    for row in doc.produits_recoltes:

        stock_entry.append(
            "items",
            {
                "item_code": row.item_code,
                "qty": row.quantite,
                "uom": frappe.db.get_value("Item", row.item_code, "stock_uom"),
                "stock_uom": frappe.db.get_value("Item", row.item_code, "stock_uom"),
                "conversion_factor": 1,
                "valuation_rate": row.cout_unitaire,
                "basic_rate": row.cout_unitaire,
                "basic_amount": (row.quantite * row.cout_unitaire),
                "amount": (row.quantite * row.cout_unitaire),
                "t_warehouse": row.warehouse,
            },
        )
    stock_entry.insert(ignore_permissions=True)

    stock_entry.submit()

    frappe.msgprint(f"Stock Entry créé : " f"{stock_entry.name}")


def get_company_from_campagne(campagne):

    # =====================================================
    # Récupérer société depuis campagne
    # =====================================================

    company = frappe.db.get_value("Campagne", campagne, "company")
    if not company:

        frappe.throw("Aucune société définie " "dans la campagne associée.")

    return company


@frappe.whitelist()
def get_surface_campagne(campagne):

    parcelle = frappe.db.get_value("Campagne", campagne, "parcelle")

    if not parcelle:
        return 0

    surface = frappe.db.get_value("Parcelle", parcelle, "surface")

    return surface or 0
