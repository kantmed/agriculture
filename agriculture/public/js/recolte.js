// Copyright (c) 2026, kantmed and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Recolte", {
// 	refresh(frm) {

// 	},
// });


frappe.ui.form.on("Recolte", {

    refresh(frm) {

        calculer_total_pourcentage(frm);
    }
});


frappe.ui.form.on(

    "Produits Recoltes",

    {

        pourcentage_cout(frm, cdt, cdn) {

            calculer_total_pourcentage(frm);
        },

        quantite(frm, cdt, cdn) {

            frm.refresh_field(
                "produits_recoltes"
            );
        }
    }
);


function calculer_total_pourcentage(frm) {

    let total = 0;

    (frm.doc.produits_recoltes || [])

    .forEach(row => {

        total += flt(
            row.pourcentage_cout
        );
    });

    frm.dashboard.clear_headline();

    frm.dashboard.set_headline(

        __("Total Pourcentage : {0}%",

        [total])

    );
}