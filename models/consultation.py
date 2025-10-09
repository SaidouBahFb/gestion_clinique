# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime

class Consultation(models.Model):
    _name = 'clinique.consultation'
    _description = "Consultation médicale"
    _order = 'date_consultation desc'
    _rec_name = 'name'
    # _inherit = ['mail.thread', 'mail.activity.mixin']  # Temporairement désactivé pour simplifier

    # Informations principales
    name = fields.Char(
        string="Référence",
        default=lambda self: _('New'),
        readonly=True,
        copy=False
    )
    
    # Participants
    patient_id = fields.Many2one(
        'clinique.patient',
        string='Patient',
        required=True,
        ondelete='cascade'
    )
    
    medecin_id = fields.Many2one(
        'clinique.medecin',
        string='Médecin consultant',
        required=True,
        ondelete='cascade'
    )
    
    # Informations temporelles
    date_consultation = fields.Datetime(
        string='Date et heure de consultation',
        required=True,
        default=fields.Datetime.now
    )
    
    duree_consultation = fields.Integer(
        string='Durée (minutes)',
        help="Durée effective de la consultation"
    )
    
    # Lien avec rendez-vous
    rendezvous_id = fields.Many2one(
        'clinique.rendezvous',
        string='Rendez-vous associé',
        help="Rendez-vous qui a donné lieu à cette consultation"
    )
    
    # Type de consultation
    type_consultation = fields.Selection([
        ('premiere', 'Première consultation'),
        ('suivi', 'Consultation de suivi'),
        ('urgence', 'Consultation d\'urgence'),
        ('controle', 'Consultation de contrôle'),
        ('specialiste', 'Consultation spécialisée'),
        ('bilan', 'Bilan de santé'),
        ('vaccination', 'Vaccination'),
        ('certificat', 'Certificat médical'),
        ('autre', 'Autre')
    ], string='Type de consultation', required=True, default='suivi')
    
    # Motif et symptômes
    motif_consultation = fields.Text(
        string='Motif de consultation',
        required=True,
        help="Raison pour laquelle le patient consulte"
    )
    
    symptomes_actuels = fields.Text(
        string='Symptômes actuels',
        help="Description des symptômes présentés par le patient"
    )
    
    historique_maladie = fields.Text(
        string='Histoire de la maladie actuelle',
        help="Évolution des symptômes et traitements antérieurs"
    )
    
    # Examen clinique
    signes_vitaux = fields.Text(
        string='Signes vitaux',
        help="Température, tension, pouls, poids, taille, etc."
    )
    
    tension_arterielle = fields.Char(string='Tension artérielle')
    temperature = fields.Float(string='Température (°C)')
    poids = fields.Float(string='Poids (kg)')
    taille = fields.Float(string='Taille (cm)')
    pouls = fields.Integer(string='Pouls (bpm)')
    
    examen_physique = fields.Text(
        string='Examen physique',
        help="Résultats de l'examen physique du patient"
    )
    
    # Diagnostic
    diagnostic_principal = fields.Text(
        string='Diagnostic principal',
        help="Diagnostic principal retenu"
    )
    
    diagnostics_secondaires = fields.Text(
        string='Diagnostics secondaires',
        help="Autres diagnostics ou hypothèses diagnostiques"
    )
    
    codes_cim10 = fields.Text(
        string='Codes CIM-10',
        help="Codes de classification internationale des maladies"
    )
    
    # Examens complémentaires
    examens_demandes = fields.Text(
        string='Examens complémentaires demandés',
        help="Analyses, radiographies, échographies, etc."
    )
    
    resultats_examens = fields.Text(
        string='Résultats d\'examens',
        help="Résultats d\'examens antérieurs ou reçus"
    )
    
    # Traitement
    traitement_prescrit = fields.Text(
        string='Traitement prescrit',
        help="Médicaments et posologies prescrits"
    )
    
    conseils_patient = fields.Text(
        string='Conseils au patient',
        help="Recommandations et conseils donnés au patient"
    )
    
    arret_travail = fields.Boolean(
        string='Arrêt de travail',
        default=False
    )
    
    duree_arret_jours = fields.Integer(
        string='Durée arrêt (jours)',
        help="Nombre de jours d'arrêt de travail prescrit"
    )
    
    # Suivi
    prochain_rdv_recommande = fields.Boolean(
        string='Prochain RDV recommandé',
        default=False
    )
    
    delai_prochain_rdv = fields.Selection([
        ('1_semaine', '1 semaine'),
        ('2_semaines', '2 semaines'),
        ('1_mois', '1 mois'),
        ('3_mois', '3 mois'),
        ('6_mois', '6 mois'),
        ('1_an', '1 an'),
        ('sur_besoin', 'Si besoin')
    ], string='Délai prochain RDV')
    
    orientation_specialiste = fields.Boolean(
        string='Orientation vers spécialiste',
        default=False
    )
    
    specialiste_recommande = fields.Char(
        string='Spécialiste recommandé',
        help="Type de spécialiste vers lequel orienter le patient"
    )
    
    # Facturation
    tarif_consultation = fields.Monetary(
        string='Tarif consultation',
        currency_field='currency_id',
        related='medecin_id.tarif_consultation',
        readonly=True
    )
    
    montant_facture = fields.Monetary(
        string='Montant facturé',
        currency_field='currency_id'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Devise',
        default=lambda self: self._get_gnf_currency()
    )
    
    mode_paiement = fields.Selection([
        ('especes', 'Espèces'),
        ('carte', 'Carte bancaire'),
        ('cheque', 'Chèque'),
        ('virement', 'Virement'),
        ('assurance', 'Prise en charge assurance')
    ], string='Mode de paiement')
    
    facture_payee = fields.Boolean(
        string='Facture payée',
        default=False
    )
    
    # Statut de la consultation
    state = fields.Selection([
        ('en_cours', 'En cours'),
        ('terminee', 'Terminée'),
        ('reportee', 'Reportée'),
        ('annulee', 'Annulée')
    ], string='Statut', default='en_cours', required=True)
    
    # Documents et pièces jointes
    ordonnance_ids = fields.One2many(
        'clinique.prescription',
        'consultation_id',
        string='Ordonnances'
    )
    
    certificats = fields.Text(
        string='Certificats émis',
        help="Liste des certificats médicaux émis"
    )
    
    # Notes et observations
    notes_privees = fields.Text(
        string='Notes privées médecin',
        help="Notes personnelles du médecin (non visibles par le patient)"
    )
    
    observations_generales = fields.Text(
        string='Observations générales'
    )
    
    # Informations de création
    date_creation = fields.Datetime(
        string='Date de création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    created_by = fields.Many2one(
        'res.users',
        string='Créé par',
        default=lambda self: self.env.user,
        readonly=True
    )
    
    # Champs calculés
    age_patient_consultation = fields.Integer(
        string='Âge du patient',
        compute='_compute_age_patient',
        store=True,
        help="Âge du patient au moment de la consultation"
    )
    
    imc = fields.Float(
        string='IMC',
        compute='_compute_imc',
        store=True,
        help="Indice de Masse Corporelle"
    )
    
    def _get_gnf_currency(self):
        """Récupère la devise Franc Guinéen (GNF)"""
        gnf_currency = self.env['res.currency'].search([('name', '=', 'GNF')], limit=1)
        if not gnf_currency:
            # Si GNF n'existe pas, utiliser la devise de la société par défaut
            return self.env.company.currency_id
        return gnf_currency
    
    @api.depends('patient_id.date_naissance', 'date_consultation')
    def _compute_age_patient(self):
        """Calcule l'âge du patient au moment de la consultation"""
        for consultation in self:
            if consultation.patient_id.date_naissance and consultation.date_consultation:
                date_consult = consultation.date_consultation.date()
                age = date_consult.year - consultation.patient_id.date_naissance.year
                if (date_consult.month, date_consult.day) < (
                    consultation.patient_id.date_naissance.month,
                    consultation.patient_id.date_naissance.day
                ):
                    age -= 1
                consultation.age_patient_consultation = age
            else:
                consultation.age_patient_consultation = 0
    
    @api.depends('poids', 'taille')
    def _compute_imc(self):
        """Calcule l'Indice de Masse Corporelle"""
        for consultation in self:
            if consultation.poids and consultation.taille:
                taille_m = consultation.taille / 100  # Conversion cm en m
                consultation.imc = consultation.poids / (taille_m ** 2)
            else:
                consultation.imc = 0
    
    @api.model
    def create(self, vals):
        """Génère automatiquement la référence"""
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('clinique.consultation') or _('New')
        
        # Récupère le tarif du médecin si pas de montant spécifié
        if 'montant_facture' not in vals and 'medecin_id' in vals:
            medecin = self.env['clinique.medecin'].browse(vals['medecin_id'])
            vals['montant_facture'] = medecin.tarif_consultation or 0
        
        return super(Consultation, self).create(vals)
    
    def name_get(self):
        """Personnalise l'affichage du nom"""
        result = []
        for consultation in self:
            date_str = consultation.date_consultation.strftime('%d/%m/%Y') if consultation.date_consultation else ''
            name = f"Consultation {consultation.patient_id.name} - {date_str}"
            result.append((consultation.id, name))
        return result
    
    def action_terminer_consultation(self):
        """Termine la consultation"""
        for consultation in self:
            if consultation.state != 'en_cours':
                raise ValidationError("Seules les consultations en cours peuvent être terminées.")
            
            consultation.write({
                'state': 'terminee',
                'duree_consultation': self._calculer_duree_consultation(consultation)
            })
            
            # Mettre à jour le rendez-vous associé s'il existe
            if consultation.rendezvous_id and consultation.rendezvous_id.state == 'en_cours':
                consultation.rendezvous_id.action_terminer()
        
        return True
    
    def _calculer_duree_consultation(self, consultation):
        """Calcule la durée de la consultation"""
        if consultation.date_creation and consultation.date_consultation:
            duree = datetime.now() - consultation.date_consultation
            return int(duree.total_seconds() / 60)  # Durée en minutes
        return 0
    
    def action_creer_ordonnance(self):
        """Ouvre le formulaire pour créer une ordonnance"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Nouvelle ordonnance',
            'res_model': 'clinique.prescription',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_consultation_id': self.id,
                'default_patient_id': self.patient_id.id,
                'default_medecin_id': self.medecin_id.id,
            }
        }
    
    def action_planifier_suivi(self):
        """Ouvre le formulaire pour planifier un rendez-vous de suivi"""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Planifier suivi',
            'res_model': 'clinique.rendezvous',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_patient_id': self.patient_id.id,
                'default_medecin_id': self.medecin_id.id,
                'default_type_rendezvous': 'suivi',
                'default_motif': f"Suivi consultation du {self.date_consultation.strftime('%d/%m/%Y')}"
            }
        }
    
    def action_imprimer_compte_rendu(self):
        """Imprime le compte-rendu de consultation"""
        # Cette méthode sera liée à un template de rapport
        return self.env.ref('gestion_clinique.report_consultation').report_action(self)
    
    @api.constrains('poids', 'taille')
    def _check_mesures_coherentes(self):
        """Vérifie que les mesures sont cohérentes"""
        for consultation in self:
            if consultation.poids and (consultation.poids < 0.5 or consultation.poids > 500):
                raise ValidationError("Le poids doit être compris entre 0.5 kg et 500 kg.")
            
            if consultation.taille and (consultation.taille < 30 or consultation.taille > 250):
                raise ValidationError("La taille doit être comprise entre 30 cm et 250 cm.")
    
    @api.constrains('temperature')
    def _check_temperature(self):
        """Vérifie que la température est cohérente"""
        for consultation in self:
            if consultation.temperature and (consultation.temperature < 30 or consultation.temperature > 45):
                raise ValidationError("La température doit être comprise entre 30°C et 45°C.")
    
    @api.constrains('pouls')
    def _check_pouls(self):
        """Vérifie que le pouls est cohérent"""
        for consultation in self:
            if consultation.pouls and (consultation.pouls < 30 or consultation.pouls > 250):
                raise ValidationError("Le pouls doit être compris entre 30 et 250 bpm.")
    
    def action_view_ordonnances(self):
        """Action pour afficher les ordonnances de la consultation"""
        action = self.env.ref('gestion_clinique.action_prescriptions').read()[0]
        action['domain'] = [('consultation_id', '=', self.id)]
        action['context'] = {
            'default_consultation_id': self.id,
            'default_patient_id': self.patient_id.id,
            'default_medecin_id': self.medecin_id.id,
        }
        return action