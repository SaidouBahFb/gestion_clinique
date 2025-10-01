# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import date, time

class Medecin(models.Model):
    _name = 'clinique.medecin'
    _description = "Médecin de la clinique"
    _order = 'nom_famille, prenom'
    _rec_name = 'prenom'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Informations personnelles
    photo = fields.Binary(string="Photo")
    prenom = fields.Char(string="Prénom", required=True)
    nom_famille = fields.Char(string="Nom de famille", required=True)
    
    # Numéro d'identification professionnel
    numero_ordre = fields.Char(
        string="N° Ordre des médecins", 
        required=True,
        help="Numéro d'inscription à l'ordre des médecins"
    )
    
    matricule_clinique = fields.Char(
        string="Matricule clinique",
        default=lambda self: _('New'),
        readonly=True,
        copy=False
    )
    
    # Informations démographiques
    date_naissance = fields.Date(string='Date de naissance')
    age = fields.Integer(string="Âge", compute='_compute_age', store=True)
    sexe = fields.Selection([
        ('masculin', 'Masculin'),
        ('feminin', 'Féminin')
    ], string='Sexe')
    
    # Informations de contact
    telephone = fields.Char(string="Téléphone", required=True)
    telephone_urgence = fields.Char(string="Téléphone urgence")
    email = fields.Char(string="Email", required=True)
    adresse = fields.Text(string='Adresse')
    
    # Informations professionnelles
    specialite_principale = fields.Selection([
        ('medecine_generale', 'Médecine générale'),
        ('cardiologie', 'Cardiologie'),
        ('dermatologie', 'Dermatologie'),
        ('endocrinologie', 'Endocrinologie'),
        ('gastroenterologie', 'Gastro-entérologie'),
        ('gynecologie', 'Gynécologie'),
        ('neurologie', 'Neurologie'),
        ('ophtalmologie', 'Ophtalmologie'),
        ('orthopedie', 'Orthopédie'),
        ('oto_rhino', 'ORL (Oto-rhino-laryngologie)'),
        ('pediatrie', 'Pédiatrie'),
        ('pneumologie', 'Pneumologie'),
        ('psychiatrie', 'Psychiatrie'),
        ('radiologie', 'Radiologie'),
        ('urologie', 'Urologie'),
        ('chirurgie_generale', 'Chirurgie générale'),
        ('anesthesie', 'Anesthésie-réanimation'),
        ('urgences', 'Médecine d\'urgence'),
        ('autre', 'Autre spécialité')
    ], string='Spécialité principale', required=True)
    
    specialites_secondaires = fields.Text(string='Spécialités secondaires')
    
    # Formation et qualifications
    diplomes = fields.Text(string='Diplômes et formations')
    universite = fields.Char(string='Université de formation')
    annee_diplome = fields.Integer(string='Année d\'obtention du diplôme', default=0)
    formations_continues = fields.Text(string='Formations continues')
    
    # Expérience
    date_debut_pratique = fields.Date(string='Date début pratique médicale')
    experience_annees = fields.Integer(
        string='Années d\'expérience', 
        compute='_compute_experience',
        store=True
    )
    
    # Emploi dans la clinique
    date_embauche = fields.Date(string='Date d\'embauche', required=True)
    statut_emploi = fields.Selection([
        ('plein_temps', 'Temps plein'),
        ('temps_partiel', 'Temps partiel'),
        ('vacataire', 'Vacataire'),
        ('consultant', 'Consultant externe'),
        ('stage', 'Stagiaire/Interne')
    ], string='Statut d\'emploi', required=True, default='plein_temps')
    
    # Horaires de travail
    horaire_lundi_debut = fields.Float(string='Lundi - Début', default=8.0)
    horaire_lundi_fin = fields.Float(string='Lundi - Fin', default=18.0)
    horaire_mardi_debut = fields.Float(string='Mardi - Début', default=8.0)
    horaire_mardi_fin = fields.Float(string='Mardi - Fin', default=18.0)
    horaire_mercredi_debut = fields.Float(string='Mercredi - Début', default=8.0)
    horaire_mercredi_fin = fields.Float(string='Mercredi - Fin', default=18.0)
    horaire_jeudi_debut = fields.Float(string='Jeudi - Début', default=8.0)
    horaire_jeudi_fin = fields.Float(string='Jeudi - Fin', default=18.0)
    horaire_vendredi_debut = fields.Float(string='Vendredi - Début', default=8.0)
    horaire_vendredi_fin = fields.Float(string='Vendredi - Fin', default=18.0)
    horaire_samedi_debut = fields.Float(string='Samedi - Début', default=0.0)
    horaire_samedi_fin = fields.Float(string='Samedi - Fin', default=0.0)
    horaire_dimanche_debut = fields.Float(string='Dimanche - Début', default=0.0)
    horaire_dimanche_fin = fields.Float(string='Dimanche - Fin', default=0.0)
    
    # Tarification
    tarif_consultation = fields.Monetary(
        string='Tarif consultation standard',
        currency_field='currency_id'
    )
    tarif_visite_domicile = fields.Monetary(
        string='Tarif visite à domicile',
        currency_field='currency_id'
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Devise',
        default=lambda self: self._get_gnf_currency()
    )
    
    # Statut et état
    statut = fields.Selection([
        ('actif', 'Actif'),
        ('conge', 'En congé'),
        ('formation', 'En formation'),
        ('suspendu', 'Suspendu'),
        ('inactif', 'Inactif')
    ], string='Statut', default='actif', required=True)
    
    disponible = fields.Boolean(
        string='Disponible pour nouveaux patients',
        default=True
    )
    
    # Langues parlées
    langues = fields.Text(string='Langues parlées')
    
    # Cabinet et équipements
    numero_cabinet = fields.Char(string='Numéro de cabinet')
    equipements_disponibles = fields.Text(string='Équipements disponibles')
    
    # Statistiques
    nombre_patients = fields.Integer(
        string='Nombre de patients suivis',
        compute='_compute_statistiques',
        store=True
    )
    
    nombre_consultations_mois = fields.Integer(
        string='Consultations ce mois',
        compute='_compute_statistiques',
        store=True
    )
    
    nombre_rendezvous = fields.Integer(
        string='Nombre de rendez-vous',
        compute='_compute_statistiques',
        store=True
    )
    
    # Notes et observations
    notes_administration = fields.Text(string='Notes administratives')
    competences_particulieres = fields.Text(string='Compétences particulières')
    
    # Relations inverses
    patient_ids = fields.One2many(
        'clinique.patient',
        'medecin_traitant_id',
        string='Patients suivis'
    )
    
    rendezvous_ids = fields.One2many(
        'clinique.rendezvous',
        'medecin_id',
        string='Rendez-vous'
    )
    
    consultation_ids = fields.One2many(
        'clinique.consultation',
        'medecin_id',
        string='Consultations'
    )
    
    prescription_ids = fields.One2many(
        'clinique.prescription',
        'medecin_id',
        string='Prescriptions'
    )
    
    def _get_gnf_currency(self):
        """Récupère la devise Franc Guinéen (GNF)"""
        gnf_currency = self.env['res.currency'].search([('name', '=', 'GNF')], limit=1)
        if not gnf_currency:
            # Si GNF n'existe pas, utiliser la devise de la société par défaut
            return self.env.company.currency_id
        return gnf_currency
    
    @api.depends('date_naissance')
    def _compute_age(self):
        """Calcule l'âge du médecin"""
        today = date.today()
        for medecin in self:
            if medecin.date_naissance:
                medecin.age = today.year - medecin.date_naissance.year - (
                    (today.month, today.day) < (medecin.date_naissance.month, medecin.date_naissance.day)
                )
            else:
                medecin.age = 0
    
    @api.depends('date_debut_pratique')
    def _compute_experience(self):
        """Calcule les années d'expérience"""
        today = date.today()
        for medecin in self:
            if medecin.date_debut_pratique:
                medecin.experience_annees = today.year - medecin.date_debut_pratique.year
            else:
                medecin.experience_annees = 0
    
    @api.depends('patient_ids', 'consultation_ids', 'rendezvous_ids')
    def _compute_statistiques(self):
        """Calcule les statistiques du médecin"""
        from datetime import datetime
        for medecin in self:
            # Nombre de patients suivis (patients ayant ce médecin comme médecin traitant)
            medecin.nombre_patients = len(medecin.patient_ids)
            
            # Consultations ce mois
            debut_mois = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            consultations_mois = medecin.consultation_ids.filtered(
                lambda c: c.date_consultation >= debut_mois
            )
            medecin.nombre_consultations_mois = len(consultations_mois)
            
            # Nombre de rendez-vous
            medecin.nombre_rendezvous = len(medecin.rendezvous_ids)
    
    def name_get(self):
        """Génère automatiquement le nom d'affichage"""
        result = []
        for medecin in self:
            name = f"Dr. {medecin.prenom} {medecin.nom_famille}"
            result.append((medecin.id, name))
        return result
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le matricule clinique"""
        if vals.get('matricule_clinique', _('New')) == _('New'):
            vals['matricule_clinique'] = self.env['ir.sequence'].next_by_code('clinique.medecin') or _('New')
        return super(Medecin, self).create(vals)
    
    def name_get(self):
        """Génère automatiquement le nom d'affichage"""
        result = []
        for medecin in self:
            name = f"Dr. {medecin.prenom} {medecin.nom_famille}"
            if medecin.specialite_principale:
                specialite = dict(medecin._fields['specialite_principale'].selection)[medecin.specialite_principale]
                name += f" - {specialite}"
            result.append((medecin.id, name))
        return result
    
    def get_horaires_jour(self, jour):
        """Retourne les horaires pour un jour donné"""
        horaires = {
            'lundi': (self.horaire_lundi_debut, self.horaire_lundi_fin),
            'mardi': (self.horaire_mardi_debut, self.horaire_mardi_fin),
            'mercredi': (self.horaire_mercredi_debut, self.horaire_mercredi_fin),
            'jeudi': (self.horaire_jeudi_debut, self.horaire_jeudi_fin),
            'vendredi': (self.horaire_vendredi_debut, self.horaire_vendredi_fin),
            'samedi': (self.horaire_samedi_debut, self.horaire_samedi_fin),
            'dimanche': (self.horaire_dimanche_debut, self.horaire_dimanche_fin),
        }
        return horaires.get(jour.lower(), (False, False))
    
    def est_disponible_creneau(self, date_heure_debut, duree_minutes=30):
        """Vérifie si le médecin est disponible pour un créneau donné"""
        # Cette méthode sera complétée avec la logique de vérification des rendez-vous
        # Pour l'instant, on vérifie juste le statut et les horaires
        if self.statut != 'actif' or not self.disponible:
            return False
        
        # Vérifier les horaires de travail pour le jour donné
        jour_semaine = date_heure_debut.strftime('%A').lower()
        jour_fr = {
            'monday': 'lundi', 'tuesday': 'mardi', 'wednesday': 'mercredi',
            'thursday': 'jeudi', 'friday': 'vendredi', 'saturday': 'samedi', 'sunday': 'dimanche'
        }
        
        debut, fin = self.get_horaires_jour(jour_fr.get(jour_semaine, ''))
        if not debut or not fin:
            return False
        
        heure_demandee = date_heure_debut.hour + date_heure_debut.minute / 60.0
        return debut <= heure_demandee <= fin
    
    @api.constrains('numero_ordre')
    def _check_numero_ordre_unique(self):
        """Vérifie que le numéro d'ordre est unique"""
        for medecin in self:
            if medecin.numero_ordre:
                autres = self.search([
                    ('numero_ordre', '=', medecin.numero_ordre),
                    ('id', '!=', medecin.id)
                ])
                if autres:
                    raise ValueError(f"Le numéro d'ordre {medecin.numero_ordre} est déjà utilisé par un autre médecin.")
    
    @api.constrains('email')
    def _check_email_format(self):
        """Vérifie le format de l'email"""
        import re
        for medecin in self:
            if medecin.email:
                if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', medecin.email):
                    raise ValueError("Le format de l'email est invalide.")
    
    def action_view_patients(self):
        """Action pour afficher les patients du médecin"""
        action = self.env.ref('gestion_clinique.action_patients').read()[0]
        action['domain'] = [('medecin_traitant_id', '=', self.id)]
        action['context'] = {
            'default_medecin_traitant_id': self.id,
            'search_default_medecin_traitant_id': self.id,
        }
        return action
    
    def action_view_consultations(self):
        """Action pour afficher les consultations du médecin"""
        action = self.env.ref('gestion_clinique.action_consultations').read()[0]
        action['domain'] = [('medecin_id', '=', self.id)]
        action['context'] = {
            'default_medecin_id': self.id,
            'search_default_medecin_id': self.id,
        }
        return action
    
    def action_view_rendezvous(self):
        """Action pour afficher les rendez-vous du médecin"""
        action = self.env.ref('gestion_clinique.action_rendezvous').read()[0]
        action['domain'] = [('medecin_id', '=', self.id)]
        action['context'] = {
            'default_medecin_id': self.id,
            'search_default_medecin_id': self.id,
        }
        return action