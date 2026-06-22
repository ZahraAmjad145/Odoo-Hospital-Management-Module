# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Hospital Management Test',
    'version': '1.0.0',
    'category': 'Hospital',
    'author': 'Odoo Mates',
    'summary': 'Hospital Management system',
    'description': """
Hospital management system
    """,
    'sequence': -100,
    # By default odoo does not support xlsx reports , it only supports pdf and html reports
    'depends': ['mail', 'product', 'report_xlsx' ,'sale'],
    # because the product.product is coming from product module thus we have added product as a dependent module for our module
    'data': ['security/ir.model.access.csv',  # remember that security file has to be imported first
             # load data files after the security and before the wizard
             'data/patient_tag_data.xml',
             'data/patient.tag.csv',
             'data/sequence_data.xml',
             'data/mail_template_data.xml',
             'wizard/cancel_appointment_view.xml',
             # order of wizard file : before the views , after the secutity
             'views/menu.xml',
             'views/patient_view.xml',
             'views/female_patient_view.xml',
             'views/appointment_view.xml',
             'views/patient_tag_view.xml',
             'views/odoo_pythonconsole_view.xml',
             'views/odoo_query_view.xml',
             'views/res_config_settings_view.xml',
             'views/operation_view.xml',
             'report/patient_details_template.xml',
             'report/report.xml',
             'report/patient_card.xml'

             ],
    'demo': [],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'assets': {},
    'application': True
}
