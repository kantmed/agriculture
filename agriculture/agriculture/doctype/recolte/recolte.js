// Copyright (c) 2026, kantmed and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Recolte", {
// 	refresh(frm) {

// 	},
// });


frappe.ui.form.on("Recolte", {

    quantite_recolte(frm) {

        calculer_rendement(frm);
    },

    campagne(frm) {

        calculer_rendement(frm);
    }
});


function calculer_rendement(frm) {

    if (!frm.doc.campagne || !frm.doc.quantite_recolte) {
        return;
    }

    frappe.call({

        method:
            "agriculture.agriculture.doctype.recolte.recolte.get_surface_campagne",

        args: {
            campagne: frm.doc.campagne
        },

        callback(r) {

            if (!r.message) {
                return;
            }

            let surface = flt(r.message);

            if (surface > 0) {

                frm.set_value(

                    "rendement",

                    frm.doc.quantite_recolte / surface
                );
            }
        }
    });
}