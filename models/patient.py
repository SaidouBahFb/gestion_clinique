# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import date
from dateutil.relativedelta import relativedelta

class Patient(models.Model):
    _name = 'clinique.patient'
    _description = "Patient de la clinique"
    _order = 'nom_famille, prenom'
    _rec_name = 'prenom'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Informations personnelles de base
    photo = fields.Binary(string="Photo du patient")
    prenom = fields.Char(string="Prénom", required=True)
    nom_famille = fields.Char(string="Nom de famille", required=True)
    
    # Numéro dossier médical (auto-généré)
    numero_dossier = fields.Char(
        string="N° Dossier", 
        default=lambda self: _('New'), 
        readonly=True, 
        copy=False,
        help="Numéro de dossier médical unique"
    )
    
    # Informations démographiques
    date_naissance = fields.Date(string='Date de naissance', required=True)
    lieu_naissance = fields.Char(string='Lieu de naissance')
    age = fields.Integer(string="Âge", compute='_compute_age', store=True)
    
    sexe = fields.Selection([
        ('masculin', 'Masculin'),
        ('feminin', 'Féminin'),
        ('autre', 'Autre')
    ], string='Sexe', required=True)
    
    situation_familiale = fields.Selection([
        ('celibataire', 'Célibataire'),
        ('marie', 'Marié(e)'),
        ('divorce', 'Divorcé(e)'),
        ('veuf', 'Veuf/Veuve'),
        ('concubinage', 'Concubinage')
    ], string='Situation familiale')
    
    # Informations de contact
    telephone = fields.Char(string="Téléphone", required=True)
    telephone_2 = fields.Char(string="Téléphone 2")
    email = fields.Char(string="Email")
    adresse = fields.Text(string='Adresse complète', required=True)
    ville = fields.Char(string='Ville')
    code_postal = fields.Char(string='Code postal')
    pays = fields.Many2one('res.country', string='Pays', default=lambda self: self.env.ref('base.gn'))
    
    # Contact d'urgence
    contact_urgence_nom = fields.Char(string="Contact d'urgence - Nom")
    contact_urgence_relation = fields.Char(string="Relation")
    contact_urgence_telephone = fields.Char(string="Téléphone d'urgence")
    
    # Informations professionnelles
    profession = fields.Char(string='Profession')
    employeur = fields.Char(string='Employeur')
    
    # Informations médicales essentielles
    groupe_sanguin = fields.Selection([
        ('a_positif', 'A+'),
        ('a_negatif', 'A-'),
        ('b_positif', 'B+'),
        ('b_negatif', 'B-'),
        ('ab_positif', 'AB+'),
        ('ab_negatif', 'AB-'),
        ('o_positif', 'O+'),
        ('o_negatif', 'O-')
    ], string='Groupe sanguin')
    
    allergies = fields.Text(string='Allergies connues')
    maladies_chroniques = fields.Text(string='Maladies chroniques')
    antecedents_medicaux = fields.Text(string='Antécédents médicaux')
    antecedents_chirurgicaux = fields.Text(string='Antécédents chirurgicaux')
    antecedents_familiaux = fields.Text(string='Antécédents familiaux')
    medications_actuelles = fields.Text(string='Médicaments actuels')
    
    # Informations d'assurance
    assurance_nom = fields.Char(string='Nom de l\'assurance')
    assurance_numero = fields.Char(string='Numéro d\'assurance')
    assurance_validite = fields.Date(string='Validité assurance')
    
    # Informations administratives
    numero_cni = fields.Char(string='Numéro CNI')
    numero_passeport = fields.Char(string='Numéro Passeport')
    
    # Statut du patient
    statut = fields.Selection([
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('decede', 'Décédé'),
        ('transfere', 'Transféré')
    ], string='Statut', default='actif', required=True)
    
    date_creation_dossier = fields.Datetime(
        string='Date création dossier', 
        default=fields.Datetime.now,
        readonly=True
    )
    
    # Relations avec autres modèles
    medecin_traitant_id = fields.Many2one(
        'clinique.medecin', 
        string='Médecin traitant'
    )
    
    # Relations inverses
    rendezvous_ids = fields.One2many(
        'clinique.rendezvous',
        'patient_id',
        string='Rendez-vous'
    )
    
    consultation_ids = fields.One2many(
        'clinique.consultation',
        'patient_id',
        string='Consultations'
    )
    
    prescription_ids = fields.One2many(
        'clinique.prescription',
        'patient_id',
        string='Prescriptions'
    )
    
    # Champs de suivi
    nombre_consultations = fields.Integer(
        string='Nombre de consultations',
        compute='_compute_nombre_consultations',
        store=True
    )
    
    nombre_rendezvous = fields.Integer(
        string='Nombre de rendez-vous',
        compute='_compute_nombre_consultations',
        store=True
    )
    
    nombre_prescriptions = fields.Integer(
        string='Nombre de prescriptions',
        compute='_compute_nombre_consultations',
        store=True
    )
    
    derniere_consultation = fields.Datetime(
        string='Dernière consultation',
        compute='_compute_derniere_consultation',
        store=True
    )
    
    # Notes et observations
    notes_medicales = fields.Text(string='Notes médicales générales')
    observations = fields.Text(string='Observations particulières')
    
    @api.depends('date_naissance')
    def _compute_age(self):
        """Calcule l'âge du patient basé sur sa date de naissance"""
        today = date.today()
        for patient in self:
            if patient.date_naissance:
                patient.age = today.year - patient.date_naissance.year - (
                    (today.month, today.day) < (patient.date_naissance.month, patient.date_naissance.day)
                )
            else:
                patient.age = 0
    
    @api.depends('consultation_ids', 'rendezvous_ids', 'prescription_ids')
    def _compute_nombre_consultations(self):
        """Calcule le nombre total de consultations, rendez-vous et prescriptions du patient"""
        for patient in self:
            patient.nombre_consultations = len(patient.consultation_ids)
            patient.nombre_rendezvous = len(patient.rendezvous_ids)
            patient.nombre_prescriptions = len(patient.prescription_ids)
    
    @api.depends('consultation_ids.date_consultation')
    def _compute_derniere_consultation(self):
        """Trouve la date de la dernière consultation"""
        for patient in self:
            if patient.consultation_ids:
                patient.derniere_consultation = max(patient.consultation_ids.mapped('date_consultation'))
            else:
                patient.derniere_consultation = False
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro de dossier"""
        if vals.get('numero_dossier', _('New')) == _('New'):
            vals['numero_dossier'] = self.env['ir.sequence'].next_by_code('clinique.patient') or _('New')
        return super(Patient, self).create(vals)
    
    def name_get(self):
        """Génère automatiquement le nom d'affichage"""
        result = []
        for patient in self:
            name = f"{patient.prenom} {patient.nom_famille}"
            if patient.age:
                name += f" ({patient.age} ans)"
            result.append((patient.id, name))
        return result
    
    def name_get(self):
        """Personnalise l'affichage du nom dans les listes"""
        result = []
        for patient in self:
            name = f"[{patient.numero_dossier}] {patient.name}"
            if patient.age:
                name += f" ({patient.age} ans)"
            result.append((patient.id, name))
        return result
    
    @api.constrains('date_naissance')
    def _check_date_naissance(self):
        """Vérifie que la date de naissance est cohérente"""
        for patient in self:
            if patient.date_naissance and patient.date_naissance > date.today():
                raise ValueError("La date de naissance ne peut pas être dans le futur.")
    
    @api.constrains('email')
    def _check_email(self):
        """Vérifie le format de l'email"""
        import re
        for patient in self:
            if patient.email:
                if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', patient.email):
                    raise ValueError("Le format de l'email est invalide.")
    
    def action_view_consultations(self):
        """Action pour afficher les consultations du patient"""
        action = self.env.ref('gestion_clinique.action_consultations').read()[0]
        action['domain'] = [('patient_id', '=', self.id)]
        action['context'] = {
            'default_patient_id': self.id,
            'search_default_patient_id': self.id,
        }
        return action
    
    def action_view_rendezvous(self):
        """Action pour afficher les rendez-vous du patient"""
        action = self.env.ref('gestion_clinique.action_rendezvous').read()[0]
        action['domain'] = [('patient_id', '=', self.id)]
        action['context'] = {
            'default_patient_id': self.id,
            'search_default_patient_id': self.id,
        }
        return action
    
    def action_view_prescriptions(self):
        """Action pour afficher les prescriptions du patient"""
        action = self.env.ref('gestion_clinique.action_prescriptions').read()[0]
        action['domain'] = [('patient_id', '=', self.id)]
        action['context'] = {
            'default_patient_id': self.id,
            'search_default_patient_id': self.id,
        }
        return action