// Copyright (c) 2026, kantmed and contributors
// For license information, please see license.txt

frappe.ui.form.on("Travail Agricole", {
    refresh(frm) {
        toggle_fields(frm);
    },
    item_code(frm, cdt, cdn) {
        console.log("Item code changed");
    },

    mode_forfaitaire: function (frm) {
        toggle_fields(frm);
    },
    campagne: function (frm) {
        filtrer_comptes(frm);
    }


});

function toggle_fields(frm) {
    let is_forfait = frm.doc.mode_forfaitaire;  // true si coché, false sinon
    console.log("Mode forfaitaire:", is_forfait);
    if (is_forfait) {
        // Mode forfaitaire : afficher le champ coût, masquer la table des entrants
        frm.toggle_reqd('cout_forfaitaire', true);
        frm.toggle_reqd('intrants_agricoles', false);
        frm.toggle_display('section_break_intrants', false);
        frm.toggle_display('cout_forfaitaire_section', true);

    } else {
        // Mode entrants : masquer le champ coût, afficher la table des entrants
        frm.toggle_reqd('cout_forfaitaire', false);
        frm.toggle_reqd('intrants_agricoles', true);
        frm.toggle_display('cout_forfaitaire_section', false);
        frm.toggle_display('section_break_intrants', true);


    }
}


frappe.ui.form.on('Intrants Agricoles', {

    item_code: function (frm, cdt, cdn) {

        calculer_cout_ligne(frm, cdt, cdn);
        console.log("Item code changed in child table");
    },
    warehouse: function (frm, cdt, cdn) {

        calculer_cout_ligne(frm, cdt, cdn);
    },

    quantite: function (frm, cdt, cdn) {

        let row = locals[cdt][cdn];

        let total =
            (row.quantite || 0) *
            (row.cout_unitaire || 0);

        frappe.model.set_value(
            cdt,
            cdn,
            'cout_total',
            total
        );
    }
});


// ======================================================
// Fonction calcul coût
// ======================================================

function calculer_cout_ligne(frm, cdt, cdn) {

    let row = locals[cdt][cdn];

    if (!row.item_code || !row.warehouse) {
        return;
    }

    frappe.call({

        method:
            "agriculture.agriculture.doctype.travail_agricole.travail_agricole.get_valuation_rate",

        args: {

            item_code: row.item_code,

            warehouse: row.warehouse
        },

        callback: function (r) {

            if (r.message !== undefined) {

                frappe.model.set_value(
                    cdt,
                    cdn,
                    'cout_unitaire',
                    r.message
                );

                let total =
                    (row.quantite || 0) *
                    (r.message || 0);

                frappe.model.set_value(
                    cdt,
                    cdn,
                    'cout_total',
                    total
                );
            }
        }
    });


}


// =====================================================
// Filtre comptes par société
// =====================================================

function filtrer_comptes(frm) {

    if (!frm.doc.campagne) {
        return;
    }

    // -------------------------------------------------
    // Récupération société depuis campagne
    // -------------------------------------------------

    frappe.call({

        method:
        "agriculture.agriculture.doctype.travail_agricole.travail_agricole.get_company_from_campagne",

        args: {

            campagne: frm.doc.campagne
        },

        callback(r) {

            if (!r.message) {
                return;
            }

            let company = r.message;

            console.log(
                "Société détectée : ",
                company
            );

            // -----------------------------------------
            // Filtre compte charge
            // -----------------------------------------

            frm.set_query(
                "compte_charge",
                function() {

                    return {

                        filters: {

                            company: company,

                            is_group: 0
                        }
                    };
                }
            );

            // -----------------------------------------
            // Filtre contrepartie
            // -----------------------------------------

            frm.set_query(
                "compte_contrepartie",
                function() {

                    return {

                        filters: {

                            company: company,

                            is_group: 0
                        }
                    };
                }
            );
        }
    });
}