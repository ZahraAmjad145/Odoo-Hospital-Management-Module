from re import search
from babel.dates import date_
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import date
from dateutil import relativedelta
import logging
import re

_logger = logging.getLogger(__name__)


class HospitalPatient(models.Model):
    _name = "hospital.patient"  # This will create a table hospital_patient in PostgreSQL
    # -- inheriting for chatter to work , we will add depends ['mail'] in manifest file
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Hospital Patient"

    name = fields.Char(string="Name",
                       tracking=True)  # to enable tracking simply add tracking = true along with the field definition ( for any of the fields you want to enable tracking for)
    # age = fields.Integer(string="Age", tracking=True)
    # below I will change the above age field to computed field by compute = _compute_method_name
    # inverse='_inverse_compute_age' : TO SPECIFY INVERSE FUNCTION for the computed field
    # search='_search_age' TO DEFINE A SEARCH FUNCTION FOR THE FIELD : age making a non stored
    # computed field searchable in odoo
    age = fields.Integer(string="Age", compute='_compute_age', inverse='_inverse_compute_age',
                         search='_search_age', tracking=True)
    date_of_birth = fields.Date(string="Date of Birth")
    ref = fields.Char(string="Reference", default="Odoo Mates")
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string="Gender", tracking=True)
    active = fields.Boolean(string="Active", default=True)
    # optional to define rec_name as by default it takes the name feild
    # _rec_name = name
    # in UI when you see Appointments string in Patient's form , it is a many to one field
    # we see that the values in the list are coming from the rec_name of appointment model
    # this is due to Name Get Function as by default name get function returns the rec_name of the model
    appointment_id = fields.Many2one('hospital.appointment', string='Appointments')
    # for adding image field in odoo
    image = fields.Image(string="Image")
    # for Many2many fields end the technical names in ids
    # syntax fields.Many2many('co-model',string)
    # many2many field will not create a column in the corresponding table but it will
    # create a separate table in the database it means upon typing select tag_ids from
    # hospital_patient; after successful database connection displays an error message
    # column "tag_ids" does not exist
    # go to ui , then settings , technical, then ManyToMany relations , group by module,check the relation name from there
    # will find this name of the relation : hospital_patient_patient_tag_rel

    tag_ids = fields.Many2many('patient.tag', string="Tags")
    appointment_count = fields.Integer(string="Appointment Count", compute='compute_appointment_count', store=True)
    appointment_ids = fields.One2many('hospital.appointment', 'patient_id', string="Appointments")
    parent = fields.Char(string="Parent")
    marital_status = fields.Selection([('married', 'Married'), ('single', 'Single')], string="Marital Status",
                                      tracking=True)
    partner_name = fields.Char(string="Partner Name")
    is_birthday = fields.Boolean(string="Birthday ?", compute='_compute_is_birthday')
    phone = fields.Char(string="Phone")
    email = fields.Char(string="Email")
    website = fields.Char(string="Website")

    # if you are creating a compute method you must assign an else statement
    # if I did not add else condition we will receive compute method failed to assign value
    # error as no value will be assigned when there is no date of birth
    @api.depends('date_of_birth')
    def _compute_age(self):
        today = date.today()
        for rec in self:
            if rec.date_of_birth:
                rec.age = today.year - rec.date_of_birth.year - (
                        (today.month, today.day) < (rec.date_of_birth.month, rec.date_of_birth.day)
                )
            else:
                rec.age = 0

    #
    # # This method calculates how many appointments each patient has.
    # # It's linked to the computed field: appointment_count.
    # # We loop over 'self' because 'self' may contain multiple records (not just one).
    # # If we used 'self' directly as a single record (like self.id), and multiple records were passed,
    # # Odoo would raise a "singleton error" — meaning we treated multiple records as one.
    # #
    # # APPOINTMENT COUNT IS A COMPUTED FIELD AND ITS VALUE IS CALCULATED USING SEARCH_COUNT METHOD
    # # BUT WE WILL CALCULATE ITS VALUE BY READ GROUP METHOD
    # @api.depends('appointment_ids')
    # def compute_appointment_count(self):
    #     for rec in self:
    #         rec.appointment_count = self.env['hospital.appointment'].search_count([
    #             ('patient_id', '=', rec.id)
    #         ])
    #         For each patient (record 'rec'), count how many hospital.appointment records
    #         have patient_id equal to this patient's ID i.e. ('patient_id', '=', rec.id)
    #         'self.env[...]' accesses the hospital.appointment model
    #         'search_count' counts how many records match the given domain
    #         hospital.patient is the main model (the patient)
    #         hospital.appointment is the co-model that stores related records (the appointments for that patient)

    ######## NOW DEFINING THE ABOVE FUNCTION USING READ GROUP METHOD #################
    ##################################################################################

    # This method will automatically run whenever the 'appointment_ids' field changes.
    # It calculates how many completed ('done') appointments each patient has because  domain=[('state', '=', 'done')]
    @api.depends('appointment_ids')  # This decorator tells Odoo to re-run this method if 'appointment_ids' is modified
    def compute_appointment_count(self):

        # Step 1: Get grouped data using read_group
        # We are accessing the hospital.appointment model using self.env
        # read_group is used to group records like SQL's GROUP BY
        # We only want appointments where state = 'done' (i.e., completed)
        # We want to group these appointments by 'patient_id'
        # And count how many times each patient_id appears (i.e., how many appointments they have)
        appointment_group = self.env['hospital.appointment'].read_group(

            # domain=[('state', '=', 'done')],  # Filter to include only completed appointments
            domain=[],
            fields=['patient_id'],  # The field we are counting/grouping by
            groupby=['patient_id']  # Grouping by patient_id so we get count per patient
        )

        # Step 2: Loop over the grouped results
        # Each item in appointment_group is a dictionary containing:
        # - 'patient_id': a tuple like (ID, display_name)
        # - 'patient_id_count': how many times this patient_id appeared (i.e., how many appointments)
        for appointment in appointment_group:
            # Step 2.1: Extract the patient_id (just the ID, not the display name)
            patient_id = appointment.get('patient_id')[0]  # e.g., if patient_id is (7, 'Ali'), we get 7

            # Step 2.2: Get the actual patient record using browse (it gives you a recordset from an ID)
            patient_rec = self.browse(patient_id)

            # Step 2.3: Update the appointment_count field of that patient with the computed count
            patient_rec.appointment_count = appointment['patient_id_count']

        # Step 3: Handle patients with zero appointments
        # After assigning counts from the read_group (above), this line ensures that if the current patient (`self`)
        # is NOT included in the appointment_group (i.e., has 0 appointments),
        # then their `appointment_count` will still be explicitly set to 0.
        # This is important because read_group only returns records that have at least 1 matching appointment.
        # Without this line, patients with 0 appointments would retain an old or incorrect count.
        self.appointment_count = 0

    #########################################################################################

    # Python Constraints
    # syntax : @api.constraints('field name on which constraint is to be applied')
    # def _check , start your function name with _check_field-name
    # for multiple fields to apply constraint on , use comma separated list
    # @api.constraints('1st field','2nd field',...), also then change the name of function accordingly
    @api.constrains('date_of_birth')
    def _check_date_of_birth(self):
        for rec in self:
            if rec.date_of_birth and rec.date_of_birth > fields.Date.today():
                raise ValidationError(_("The entered date of birth is not acceptable!"))

    ###########################################################################################################
    # Adding Constraints By Myself :
    # Phone Number Constraint :
    @api.constrains('phone')
    def _check_valid_phone(self):
        for rec in self:
            phone = rec.phone
            if not phone:
                continue  # Allow empty phone number

            # Must contain only digits or '+' at the start
            if not re.fullmatch(r'\+?\d+', phone):
                raise ValidationError(
                    "Phone number must contain only digits, optionally starting with '+'."
                )

            if phone.startswith('+92'):
                # Ensure format: +923XXXXXXXXX (13 characters total)
                if not re.fullmatch(r'\+923\d{9}', phone):
                    raise ValidationError(
                        "Invalid international format.\n\n"
                        "Use: +923XXXXXXXXX\n"
                        "(Exactly 13 characters: +92 followed by 3XXXXXXXXX without spaces or dashes.)"
                    )
            elif phone.startswith('03'):
                # Ensure format: 03XXXXXXXXX (11 characters total)
                if not re.fullmatch(r'03\d{9}', phone):
                    raise ValidationError(
                        "Invalid local format.\n\n"
                        "Use: 03XXXXXXXXX\n"
                        "(Exactly 11 digits, no spaces or symbols.)"
                    )
            else:
                raise ValidationError(
                    "Phone number must start with '+923' (international) or '03' (local)."
                )

    # Email Constraint :
    @api.constrains('email')
    def _check_valid_email(self):
        for rec in self:
            email = rec.email
            if not email:
                continue

            if not isinstance(email, str):
                raise ValidationError("Email must be a string.")

            # Split email into local part and domain
            if '@' not in email:
                raise ValidationError("Email must contain '@' symbol.")

            local_part, domain = email.rsplit('@', 1)

            if domain != 'gmail.com':
                raise ValidationError("Email must end with '@gmail.com'.")

            if not local_part:
                raise ValidationError("Email must have text before '@gmail.com'.")

            # Dot rules
            if '..' in local_part:
                raise ValidationError("Email must not contain consecutive dots (..).")

            if local_part.startswith('.') or local_part.endswith('.'):
                raise ValidationError("Email must not start or end with a dot (.)")

            # Valid character check
            if not re.fullmatch(r'[a-zA-Z0-9.]+', local_part):
                raise ValidationError("Email can only contain letters, digits, or single dots (.) before '@gmail.com'.")

            # Start and end character check
            if not re.match(r'^[a-zA-Z0-9]', local_part):
                raise ValidationError("Email must start with a letter or digit.")

            if not re.match(r'.*[a-zA-Z0-9]$', local_part):
                raise ValidationError("Email must end with a letter or digit.")

        # Website URL Constraint :

    @api.constrains('website')
    def _check_website_format(self):
        for rec in self:
            website = rec.website
            if not website:
                continue  # Allow empty websites

            website = website.strip()

            # 1. Spaces are not allowed
            if ' ' in website:
                raise ValidationError("Website URL must not contain spaces.")

            # 2. Consecutive dots are not allowed
            if '..' in website:
                raise ValidationError("Website URL must not contain consecutive dots ('..').")

            # 3. Starts with 'http' but not valid scheme
            if website.startswith('http') and not re.match(r'^https?://', website):
                raise ValidationError("URL must start with 'http://' or 'https://' if using protocol.")

            # 4. At least one dot required to separate domain/extension
            if '.' not in website:
                raise ValidationError(
                    "URL must contain a dot (.) separating domain and extension, e.g., 'example.com'.")

            # 5. If starts with www., make sure a domain follows
            if website.startswith("www.") and len(website.split(".")) < 2:
                raise ValidationError("Please provide a valid domain after 'www.'. Example: 'www.example.com'")

            # 6. Final overall pattern check (subdomains and multi-level domains allowed)
            pattern = re.compile(
                r'^(https?://)?'  # Optional http/https
                r'(www\.)?'  # Optional www.
                r'([a-zA-Z0-9-]+\.)+'  # One or more domain parts ending with dot
                r'[a-zA-Z]{2,}'  # Final extension (e.g., com, pk, edu)
                r'(/[^\s]*)?$'  # Optional path
            )
            if not pattern.match(website):
                raise ValidationError(
                    "Invalid website format. Examples of valid URLs:\n"
                    "- https://example.com\n"
                    "- http://www.example.com\n"
                    "- www.example.com\n"
                    "- example.com\n"
                    "- https://flexstudent.nu.edu.pk"
                )

    # Partner_Name and Parent Field Constraint :
    @api.constrains('partner_name', 'parent')
    def _check_alphabets_only(self):
        pattern = re.compile("^[A-Za-z ]+$")  # allows alphabets and spaces

        for record in self:
            if record.partner_name and not pattern.match(record.partner_name):
                raise ValidationError("Partner Name must contain alphabets only.")
            if record.parent and not pattern.match(record.parent):
                raise ValidationError("Parent field must contain alphabets only.")

    #############################################################################################################

    # ADDING INVERSE FUNCTION FOR A COMPUTED FIELD
    # relativedelta is used to subtract years, days or months from date time
    @api.depends('age')
    def _inverse_compute_age(self):
        today = date.today()
        for rec in self:
            rec.date_of_birth = today - relativedelta.relativedelta(years=rec.age)
        return

    # syntax : function_name(self,operator,value)
    # this function will be executed when we search by age
    # thus it will return some domain
    def _search_age(self, operator, value):
        date_of_birth = date.today() - relativedelta.relativedelta(years=value)
        start_of_year = date_of_birth.replace(day=1, month=1)
        end_of_year = date_of_birth.replace(day=31, month=12)
        _logger.info(f"Start: {start_of_year}")
        _logger.info(f"End: {end_of_year}")
        _logger.info(f"Date of Birth: {date_of_birth}")
        return [('date_of_birth', '>=', start_of_year), ('date_of_birth', '<=', end_of_year)]

    # ON DELETE DECORATOR IN ODOO
    # api on delete will get triggered on deleting a record
    # at_uninstall = False : this function will not get executed at uninstalling a module
    @api.ondelete(at_uninstall=False)
    def _check_appointments(self):
        for rec in self:
            if rec.appointment_ids:
                raise ValidationError(_("You cannot delete a patient with Appointments!"))

    # Overriding a create method in Odoo : this how we can inherit a create method in odoo
    # @api.model
    # def create(self, vals):
    #     _logger.info('Created a new record successfully!', vals)
    #     vals['ref'] = 'OMTEST'
    #     return super(HospitalPatient, self).create(vals)

    # vals['ref'] = 'OMTEST' means that upon creating new record in module om_hospital
    # if we do not specify the value of reference , it will automatically be OMTEST or
    # if upon creation any value is specified it will be re-written to 'OMTEST' but after
    # creation if the value of this field is edited to some other value , it will
    # not trace back to 'OMTEST'
    # upon creating the new record we have to generate a sequence in reference field
    # thus we have to override the create method

    @api.model
    def create(self, vals):
        _logger.info("Creating new patient record with sequence...")
        vals['ref'] = self.env['ir.sequence'].next_by_code('hospital.patient')
        return super(HospitalPatient, self).create(vals)

    # next_by_code is a function defined inside sequence model (we are passing the code of the sequence)
    # in our sequence.xml file we defined <field name="code">hospital.patient</field>
    # thus we need to pass hospital.patient

    # overriding/inheriting write method in odoo
    # for write method there is no need to give any decorator like @api.model
    def write(self, vals):
        for rec in self:
            # check if 'ref' is not in vals or it is empty, then generate a new sequence
            if not rec.ref and not vals.get('ref'):
                vals['ref'] = rec.env['ir.sequence'].next_by_code('hospital.patient')
        return super(HospitalPatient, self).write(vals)

    # if not self.ref and vals.get('ref'):
    #           vals['ref'] = self.env['ir.sequence'].next_by_code('hospital.patient')
    # This will allow sequence generation in reference field if i try to edit the record
    # i.e. invoking a write method and reference field is empty
    # vals.get('ref'):this is for that if i myself write any value in refence field
    # then sequential value should not get generated

    # def name_get(self):
    #     patient_list = []
    #     for record in self:
    #         name = record.ref + ' ' + record.name
    #         # we have to return a tuple
    #         patient_list.append((record.id, name))
    #     return patient_list

    # we can achieve the same functionality as above without writing 4 to 5 lines of code
    def name_get(self):
        return [(record.id, "%s : %s" % (record.ref, record.name)) for record in self]

    def action_test(self):
        _logger.info("Clicked")
        return

    @api.depends('date_of_birth')
    def _compute_is_birthday(self):
        for rec in self:
            is_birthday = False
            if rec.date_of_birth:
                today = date.today()
                if today.day == rec.date_of_birth.day and today.month == rec.date_of_birth.month:
                    is_birthday = True
            rec.is_birthday = is_birthday

    def action_view_appointments(self):
        # Return an action dictionary to open the appointment view for this patient
        return {
            'name': ('Appointments'),  # Title shown on the window/tab when it opens
            'res_model': 'hospital.appointment',  # The model whose records will be displayed
            'view_mode': 'list,form,calendar,activity',  # The views to show (tree/list, form, calendar, activity)
            'context': {'default_patient_id': self.id},
            # Pre-fill patient_id when creating a new record with current patient
            'domain': [('patient_id', '=', self.id)],  # Filter: show only appointments linked to this patient
            'target': 'current',  # Open the view in the current window/tab
            'type': 'ir.actions.act_window',  # This tells Odoo it's a window action
        }
