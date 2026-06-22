import random
# we have to import this new model in the init file
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from datetime import date
import logging

_logger = logging.getLogger(__name__)


class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    ##############################################################
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Hospital Appointment"
    # ORDER ATTRIBUTE IN ODOO
    # if order is not specified with the field , it is taken as ascending order by default
    _order = 'id desc'
    _rec_name = 'ref'
    # This will create a table hospital_patient in PostgreSQL
    # -- inheriting for chatter to work , we will add depends ['mails'] in manifest file
    # since we can select from patients when taking appointments , thei gender should automatically
    # be determined thus using related ....
    # selection attribute will be ignored due to related thus no need to mention
    # Selection([('male', 'Male'), ('female', 'Female')], string="Gender",related = ...)
    # by default related fields are read only
    # to make them editable add a key : readonly = False
    # making change in gender will be reflected in Patients part as well
    #########################################################################################
    gender = fields.Selection(related='patient_id.gender', readonly=False)
    ##########################################################################################
    # this is a Many2one field , where patient names are visible in drop down however
    # two or more patients may have same names , in this case it will be confusing therefore
    # we need to provide name along with the combination of an attribute that is unique
    # for every patient , Since reference is a sequential field and is unique for every patient
    # it is helpful to show the combination of patient's name and reference to distinguish
    # it is achievable using name get function in odoo

    # ONDELETE CASCADE AND ONDELETE RESTRICT
    patient_id = fields.Many2one(comodel_name='hospital.patient', string="Patient", ondelete='cascade', tracking=1)
    # patient_id = fields.Many2one(comodel_name='hospital.patient', string="Patient", ondelete='restrict')

    operation_id = fields.Many2one(
        comodel_name='hospital.operation',
        string="Operation")

    # adding date and time field
    # when you are adding date it is better to use date key word in naming
    # adding default values for date and time fields
    appointment_time = fields.Datetime(string='Appointment Time', default=fields.Datetime.now)

    booking_date = fields.Date(string='Booking Date', default=fields.Date.context_today, tracking=True)

    ref = fields.Char(string="Reference", help="Reference from patient record")
    # selecting from the current users
    # tracking = true means by default tracking = 100 , however tracking = integer value works perfectly fine
    # lower the value , it will appear first in the chatter
    doctor_id = fields.Many2one('res.users', dtring='Doctor', tracking=3)
    #####################################################
    active = fields.Boolean(string="Active", default=True)
    # to display on top
    prescription = fields.Html(String="Prescription")
    # whenever you define a One2many field it has to end as ids thus
    # syntax : ('the model that is needed to be shown',Many2one field of new model refering to Original Model, string)
    # here appointment id is relational field pointing to hospital.appointment model
    pharmacy_line_ids = fields.One2many('appointment.pharmacy.lines', 'appointment_id', string="Pharmacy Lines")

    # for temporary purpose
    hide_sales_price = fields.Boolean(string="Hide Sales Price")
    ###################################################################################
    # Company linked to this appointment.
    # This helps identify which company's currency settings should apply.
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company  # Sets default to the current user's company
    )

    # Currency used for this appointment, based on the selected company.
    # This is needed so related models (like AppointmentPharmacyLine) can use this currency for monetary fields.
    currency_id = fields.Many2one(
        'res.currency',
        related='company_id.currency_id',  # Automatically fetches currency from the selected company
        string="Currency",
        readonly=True
    )
    #####################################################################################

    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Low'),
        ('2', 'High'),
        ('3', 'Very High')
    ], string="Priority")
    # now add the above field inside the form view
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_consultation', 'In Consultation'),
        ('done', 'Done'),
        ('cancel', 'Cancelled')
    ], default='draft', string="Status", required=True, tracking=2)
    # required = True means there will be no record without state
    # now define the above field inside the corresponding view

    progress = fields.Integer(string="Progress", compute='_compute_progress')
    duration = fields.Float(string="Duration", tracking=4)

    ##################################################################################
    name = fields.Char(string='Appointment ID', required=True, copy=False, readonly=True, default='New')

    ##################################################################################
    total_amount = fields.Monetary(
        string="Total Amount: ",
        compute='_compute_total_amount',
        currency_field='currency_id',
        store=True
    )

    ############################################################################################################################################################################################
    # booking_date = fields.Datetime(string='Booking Date', default=fields.Datetime.now)
    # end_date = fields.Datetime(string='End Date')  # Required to capture drag end
    #
    # duration = fields.Float(string='Duration (Hours)', compute='_compute_duration', store=True)
    #
    # # @api.depends('booking_date', 'end_date')
    # # def _compute_duration(self):
    # #     for rec in self:
    # #         if rec.booking_date and rec.end_date:
    # #             # Calculate the difference including time precision
    # #             delta = rec.end_date - rec.booking_date
    # #             rec.duration = delta.total_seconds() / 3600  # Convert total seconds to hours
    # #         else:
    # #             rec.duration = 0.0
    #
    # @api.depends('booking_date', 'end_date')
    # def _compute_duration(self):
    #     for rec in self:
    #         if rec.booking_date and rec.end_date:
    #             delta = rec.end_date - rec.booking_date
    #             rec.duration = delta.days * 24  # Convert days to hours
    #         else:
    #             rec.duration = 0.0
    ##################################################################################################################################################################################################

    ##################################################################################
    # Adding Constraints :

    @api.onchange('booking_date')
    def _onchange_booking_date(self):
        if self.booking_date and self.booking_date < date.today():
            self.booking_date = date.today()  # reset to current date
            return {
                'warning': {
                    'title': "Invalid Booking Date",
                    'message': "Booking date cannot be in the past. It has been reset to today's date.",
                }
            }

    # Triggered when record is saved (form or backend)
    @api.constrains('booking_date')
    def _check_booking_date_not_past(self):
        for record in self:
            if record.booking_date and record.booking_date < date.today():
                raise ValidationError("Booking date cannot be in the past.")

    ##################################################################################
    @api.depends('pharmacy_line_ids.price_subtotal')
    def _compute_total_amount(self):
        for rec in self:
            rec.total_amount = sum(line.price_subtotal for line in rec.pharmacy_line_ids)

    def set_line_number(self):
        sl_no = 0
        for line in self.pharmacy_line_ids:
            sl_no += 1
            line.sl_no = sl_no
        return

        # GENERATING Line no. for one2many fields in odoo

    # Now serial number is being generated upon creating a new appointment ,but if we edit an
    # an already existing appointment , serial number is not being generated sequentially
    # This is because upon updating, write method is triggered and upon creating ,create method
    # is triggered , here we have only over-ridden create method for serial number logic
    # to achieve correct results , let's override write method as well
    # REMEMBER : Overriding Create and Write Methods in Original Model i.e. the one to
    # which One2Many field actually belongs to
    # As we have added the same code in write and create method , to avoid redundancy
    # lets generalize the code by creation a method
    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('hospital.appointment')
        res = super(HospitalAppointment, self).create(vals)
        res.set_line_number()
        return res

    # @api.model
    # def write(self, vals):
    #     res = super(HospitalAppointment, self).write(vals)
    #     self.set_line_number()
    #     return res

    def write(self, vals):
        res = super(HospitalAppointment, self).write(vals)
        self.set_line_number()
        return res

    # Overriding unlink method in odoo
    def unlink(self):
        for record in self:
            if record.state != 'draft':
                raise ValidationError(_("You can delete an appointment in draft state only!"))
        return super(HospitalAppointment, self).unlink()

    ######################################################################
    @api.onchange('patient_id')
    def onchange_patient_id(self):
        # Check if a patient is selected before accessing its reference
        self.ref = self.patient_id.ref if self.patient_id else False
        _logger.info('Test')

    #     URL ACTION
    def action_test(self):
        return {
            'type': 'ir.actions.act_url',
            # 'target': 'self',
            # specifying the target as self means redirected to url within the same tab rather than a new tab being opened
            # to open in a new page either do not specify the target or write :
            'target': 'new',
            'url': 'https:www.odoo.com'
        }

    # if we remove 'fadeout': 'slow' the rainbow will not automatically disappear from the screen
    # rather it will remain their until any action is performed on the screen
    def action_in_consultation(self):
        for rec in self:
            # When the 'In Consultation' button is clicked, set the record state to 'in_consultation'
            if rec.state == 'draft':
                rec.state = 'in_consultation'

    def action_done(self):
        for rec in self:
            # When the 'Mark as Done' button is clicked, set the record state to 'done'
            rec.state = 'done'
        return {  # RETURNS RAINBOW-MAN EFFECT
            'effect': {
                'fadeout': 'slow',
                'message': 'Done',  # adding a message which needs to be displayed on UI
                'type': 'rainbow_man'
            }
        }

    # two ways to launch wizard from button , either through python code i.e. type object or either through xml file i.e. type action
    # we want rather than moving the state to cancelled upon clicking cancel button , a wizard for appointment cancellation should be launched
    #     def action_cancel(self):
    #         for rec in self:
    #             # When the 'Cancel' button is clicked, set the record state to 'cancel'
    #             rec.state = 'cancel'

    # we want that upon clicking cancel button of type action , a wizard is opened
    def action_cancel(self):
        action = self.env.ref('om_hospital.action_cancel_appointment').read()[0]
        return action

    def action_draft(self):
        for rec in self:
            # When the 'Reset to Draft' button is clicked, set the record state to 'draft'
            rec.state = 'draft'

    def action_notification(self):
        # 'om_hospital.action_hospital_patient' : in debug mode , click the debug icon
        # -> User Interface/Actions : copy its External_Id
        # by self.env we are returning the object of 'om_hospital.action_hospital_patient' in action
        action = self.env.ref('om_hospital.action_hospital_patient')
        # Notification pop-up can be used to redirect to a particular model upon trigering an action
        # previously we were unable to redirect as we were passing the message as a variable but message
        # is needed to be kept '%s' i.e. empty which will be replaced by label': self.patient_id.name,
        # this is only necessary when redirection is intended , otherwise just showing up notification
        # will work with setting message as a variable , and in that case no need to add the 'links' section
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _("Click to open the patient records"),
                'message': '%s',
                'type': 'success',
                # 'type': 'success' => notification in green color
                # 'type': 'warning' => notification in light orange color
                # 'type': 'danger'  => notification in red color
                'links': [{
                    'label': self.patient_id.name,
                    # corrected URL format to redirect to patient record list
                    'url': f'#action={action.id}&id={self.patient_id.id}&model=hospital.patient'
                }],
                # 'sticky': False,  # 'sticky' : False means pop-up disappears after a few seconds
                # for 'sticky': False , the notification remains there until user manually closes it
                'sticky': True,

                # RETURN ACTION WITH STICKY NOTIFICATION ---> Working of next tag
                # Along with displaying notification , it will be redirected to current
                # patient's record
                'next': {
                    'type': 'ir.actions.act_window',  # as I need to open a new window action
                    'res_model': 'hospital.patient',  # as I need to return to patients model
                    'res_id': self.patient_id.id,  # as I have to show current patient's record
                    'views': [(False, 'form')],  # to open the form view (not list/tree)
                }

            }
        }

    @api.depends('state')
    def _compute_progress(self):
        for rec in self:
            # When the 'Reset to Draft' button is clicked, set the record state to 'draft'
            if rec.state == 'draft':
                # random value between 0 and 25
                # for this we have imported a package import random
                # progress = random.randrange(0,25)
                progress = 25
            elif rec.state == 'in_consultation':
                # progress = random.randrange(25,99)
                progress = 50
            elif rec.state == 'done':
                progress = 100
            else:
                progress = 0
            rec.progress = progress

            # ODOO WHATSAPP INTEGRATION

    def action_whatsapp(self):
        # Ensure patient has a phone number before proceeding
        if not self.patient_id.phone:
            raise ValidationError(_("Missing Phone Number in patient record"))

        # Compose WhatsApp message using patient's name
        # In order to bold add * before and after the string , in order to italicize
        # add underscore _ before and after the string , to strikethrough use ~ before
        # and after text , for monospace use ``` before and after the text
        message = 'Hi *%s* , your *reference number* is : %s,Thank you' % (self.patient_id.name, self.ref)

        # Build WhatsApp API URL correctly with both phone number and message
        whatsapp_api_url = 'https://api.whatsapp.com/send?phone=%s&text=%s' % (
            self.patient_id.phone, message
        )
        # The below line basically the function message_post is responsible
        # for posting the message in chatter , subject="Whatsapp Message" is not mandatory
        # moreover we can directly do body='Test Message' rather than first assigning it to
        # a variable message
        # MESSAGE POST FUNCTION IN ODOO
        self.message_post(body=message, subject="Whatsapp Message")
        # Return an action to open WhatsApp URL in a new browser tab
        return {
            'type': 'ir.actions.act_url',
            'target': 'new',
            'url': whatsapp_api_url
        }

    def action_send_mail(self):
        # to get the record-set/object of om_hospital.appointment_mail_template in template
        template = self.env.ref('om_hospital.appointment_mail_template')
        for rec in self:
            # send email only if patient has an email
            if rec.patient_id.email:
                # until here the sent email will be in outgoing state
                # template.send_mail(rec.id)
                # if you need to send the email immediately , use force_send=True
                # Now it will be in Delivery Failed state as I haven't configured the
                # outgoing mail server yet
                # We can pass the Subject from python side as well, if we pass like this
                # subject will be taken from here rather than taking from email template
                # email_values = {'subject': 'Test OM'}
                # template.send_mail(rec.id, force_send=True, email_values=email_values)
                template.send_mail(rec.id, force_send=True)


# there is no issue in creating a new model inside an existing file, it is completely fine to create a new .py file
class AppointmentPharmacyLine(models.Model):
    _name = "appointment.pharmacy.lines"
    _description = "Appointment Pharmacy Lines"
    # considering the product in odoo as medicine
    product_id = fields.Many2one('product.product', required=True)
    # DECIMAL ACCURACY IN ODOO : digits='Product Price'
    # In debug mode , move to Settings->Technical->Database Structure/Decimal Accuracy
    # You will find there Product Price with its decimal accuracy, here digits='Product Price'
    # means price_unit will have the same accuracy i.e. number of digits after decimal point as
    # that of Product Price , but this alone will not work , rather xml side needs modification as well
    # where we have specified this field in xml side , we have to add  options="{'currency_field': 'currency_id', 'field_digits': True}"
    # particularly 'field_digits': True
    price_unit = fields.Float(related='product_id.list_price', string="Sales Price", digits='Product Price')
    qty = fields.Integer(string='Quantity', default=1)

    # whenever you define a new model(i.e. class) you have to give secutity
    # for that model in csv file
    # in the newly created model I have defined a Many2one field
    # for the working of One2many field we need a Many2one field refering to the original model
    appointment_id = fields.Many2one('hospital.appointment', string='Appointment')
    # GENERATING LINE NO. FOR ONE2Many Field : here we are generating line number for
    # pharmacy_line_ids field which is a one2many field inside hospital.appointment model
    # but we are defining sl_no it in AppointmentPharmacyLine because co-model for
    # pharmacy_line_ids is AppointmentPharmacyLine
    sl_no = fields.Integer(string="SNO.")
    #             MONETARY FIELD IN ODOO
    # # If the technical name of the currency field is currency_id , there is no need to explicitly
    # # specify the currency field as given below "
    # currency_id = fields.Many2one('res.currency', related='appointment_id.currency_id')
    # price_subtotal = fields.Monetary(string="Subtotal", compute='_compute_price_subtotal')

    # But if we use technical name other than currency_id , not explicitly specifying currency field
    # will raise server error , thus we have to add currency_field='the name ypu have used'
    # in my case it is company_currency_id shown below, also replace it in the corresponding view

    # company_currency_id is a Many2one field.
    # It fetches the currency from the appointment_id, which is a related field.
    # So if the appointment (parent record) uses USD, this will automatically show USD here.
    # I want the currency used in the parent appointment to also apply to this pharmacy line."
    company_currency_id = fields.Many2one('res.currency', related='appointment_id.currency_id')
    # Monetary field have default decimal accuracy of the associated currency
    # which can be checked from Apps->Invoicing->Configurations/Accounting->Currencies
    # Select the currency,and you can see its decimal accuracy
    price_subtotal = fields.Monetary(string="Subtotal", compute='_compute_price_subtotal',
                                     currency_field='company_currency_id')

    @api.depends('price_unit', 'qty')
    def _compute_price_subtotal(self):
        for rec in self:
            rec.price_subtotal = rec.price_unit * rec.qty

    ##################################################################################################################################################################################################
    # ADDING CONSTRAINTS ON FIELDS
    # Constraint on Quantity Field : qty must be positive or 0 but not negative

    @api.onchange('qty')
    def _onchange_qty(self):
        if self.qty is not None and self.qty < 0:
            self.qty = 1
            return {
                'warning': {
                    'title': "Invalid Quantity",
                    'message': "Quantity cannot be negative. It has been reset to 1.",
                }
            }

    ##################################################################################################################################################################################################
