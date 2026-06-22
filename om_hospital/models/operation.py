from odoo import models, fields, api, _


class HospitalOperation(models.Model):
    _name = "hospital.operation"
    _description = "Hospital Operation"
    # for disappearing already existing fields like create_date , create_uid , write_date , write_uid
    # once you add _log_access = False , these fields will be dropped from the table i.e. thse will not
    # be added to the table but _log_access = False cannot be used with Transient Model
    _log_access = False
    # necessary with widget="handle" , where widget="handle" allows drag drop functionality
    # and _order='sequence' does not reset the dragged record back to its original location upon refreshing
    # because when we are dragging , odoo is changing value for sequence i.e the field along which
    # widget="handle" is used
    _order = 'sequence,id'

    doctor_id = fields.Many2one('res.users', string='Doctor')
    operation_name = fields.Char(string="Name")
    # REFERENCE FIELD IN ODOO : we can specify whichever model we have to select from
    # We can specify it as a list of tuples, once we select the model, it will show
    # another field to select the record from that model
    # reference field will store the data in the database as a string as model_name , id
    # whereas Many2one field will store the data in the database as integer
    reference_record = fields.Reference(
        selection=[('hospital.patient', 'Patient'), ('hospital.appointment', 'Appointment')], string="Record")
    sequence = fields.Integer(string="Sequence")

    def name_get(self):
        return [(rec.id, rec.operation_name) for rec in self]

    # NAME CREATE FUNCTION
    # it will come into role when we do not have a rec_name or a field with technical_name : name
    # here name refers to the value entered by the user which he/she want to create
    # we want this name value tobe transferred to operation_name field thus
    # elf.create({'operation_name':name}).name_get()[0]
    @api.model
    def name_create(self, name):
        return self.create({'operation_name': name}).name_get()[0]
