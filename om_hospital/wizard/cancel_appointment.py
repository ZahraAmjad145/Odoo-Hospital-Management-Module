from odoo import models, fields, api, _
from datetime import date
from odoo.exceptions import ValidationError
from dateutil import relativedelta
import datetime
import logging

_logger = logging.getLogger(__name__)


class CancelAppointmentWizard(models.TransientModel):
    _name = "cancel.appointment.wizard"
    _description = "Cancel Appointment Wizard"

    # whenever we inherit a default get function we have to place before the field definitions
    # super(Class name , self)
    # default_get(argument other than self)
    # Active id in odoo through python side by default_get function
    # upon clicking cancel , a pop-up will appear  , On wizard there is a field
    # labeled as Appointment on the form but its technical name is appointment_id
    # upon clicking cancel it should automatically get the appointment_id
    # this is obtained through res['appointment_id'] = self.env.context.get('active_id')

    @api.model
    def default_get(self, fields):
        res = super(CancelAppointmentWizard, self).default_get(fields)

        # assigning current date to the field date_cancel as its default value via default_get function
        if 'date_cancel' in fields:
            res['date_cancel'] = datetime.date.today()

        # assign active appointment from context
        if 'appointment_id' in fields and self.env.context.get('active_id'):
            res['appointment_id'] = self.env.context['active_id']

        return res

    # only show those appointments to be cancelled which are in draft state and either have
    # low , normal/medium or no priority , the below is and operation between state ='draft' and priority
    # in False, low or normal , but in order to see result based upon or operation we need
    # domain=['|',('state', '=', 'draft'), ('priority', 'in', ('0', '1', False))]
    # AND operation :  domain=[('state', '=', 'draft'), ('priority', 'in', ('0', '1', False))]
    # same domain application can be achieved through xml side as well , this is its python application
    appointment_id = fields.Many2one('hospital.appointment', string="Appointment")
    reason = fields.Text(string="Reason", default="Test Reason")
    date_cancel = fields.Date(string="Cancellation Date")

    # we will b e inheriting the default get function and we will be setting the
    # default value for this field as current date

    # raising validation error in odoo
    def action_cancel(self):
        # TO GET VALUE FROM SETTINGS IN CODE
        # SYNTAX : self.env[model name which is ir.config_parameter, get_param (key) defined
        # as config_parameter='om_hospital.cancel_day' in res_config_settings.py file

        cancel_day = self.env['ir.config_parameter'].sudo().get_param('om_hospital.cancel_day')
        # by-default we are receiving the days as string thus int(cancel_day)

        if not self.appointment_id:
            raise ValidationError(_("No appointment is linked to this record."))

        if not self.appointment_id.booking_date:
            raise ValidationError(_("The appointment has no booking date."))

        allowed_date = self.appointment_id.booking_date - relativedelta.relativedelta(days=int(cancel_day))
        if allowed_date < date.today():
            raise ValidationError(_("Sorry, cancellation is not allowed within the restricted days."))
        self.appointment_id.state = 'cancel'
        # # HOW TO EXECUTE SQL QUERIES IN ODOO
        # # query = """select name from hospital_patient"""
        # query = """select id , patient_id from hospital_appointment where id = %s and name = %s """ %(self.appointment_id.id, self.name)
        # self.env.cr.execute(query)
        # # self.cr.execute(query) # would work fine as well
        # patients = self.env.cr.dictfetchall()
        # patients = self.env.cr.dictfetchone()
        # _logger.info(patients)

        # THIS PREVENTS THE CLOSING OF WIZARD IN ODOO : We have to get the same action/view
        # on clicking the button : Cancel so that wizard remains there
        # return {
        #     'type': 'ir.actions.act_window',
        #     'view_mode': 'form',  # Defines that the view to be opened is a 'form' view
        #     'res_model': 'cancel.appointment.wizard',  # The model to be used for the form view (wizard model)
        #     'target': 'new',  # Opens the form in a new modal dialog (popup)
        #     'res_id': self.id
        #     # The ID of the current record to load in the form (pre-fills the wizard with current record)
        # }

        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }

    # because I need to open this record itself

    # to reload the screen automatically without any need of reloading manually

# self.appointment_id will give the selected appointment
# fields.Date.today() gives the current date
